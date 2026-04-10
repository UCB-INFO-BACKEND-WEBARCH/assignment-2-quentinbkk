from flask import Blueprint, request, jsonify                                                     
from app import db                                                                                
from app.models import Task, Category                                                             
from app.schemas import TaskSchema                                                                
from datetime import datetime, timezone
import redis                                                                            
from rq import Queue                                                                    
from jobs import send_due_date_notification                                             
import os  

tasks_bp = Blueprint("tasks", __name__)                                                           
task_schema = TaskSchema()               
tasks_schema = TaskSchema(many=True)                                                              

@tasks_bp.route("/tasks", methods=["GET"])
def get_tasks():
    completed = request.args.get("completed")
    query = Task.query
    if completed is not None:
        completed_bool = completed.lower() == "true"
        query = query.filter(Task.completed == completed_bool)
    tasks = query.all()
    return jsonify(tasks_schema.dump(tasks)), 200

@tasks_bp.route("/tasks/<int:id>", methods=["GET"])  
def get_task(id):
    task = Task.query.get(id)                                                           
    if task is None:
        return jsonify({"error": "Task not found"}), 404                                
    return jsonify(task_schema.dump(task)), 200

@tasks_bp.route("/tasks", methods=["POST"])                                             
def create_task():                                                                      
    data = request.get_json()                                                           
    errors = task_schema.validate(data)                                                 
    if errors:                                                                          
        return jsonify({"errors": errors}), 400
                                                                                        
    if data.get("category_id"):                                                         
        if not Category.query.get(data["category_id"]):
            return jsonify({"errors": {"category_id": ["Category not found"]}}), 400    
                                                                                        
    task = Task(
        title=data["title"],                                                            
        description=data.get("description"),
        completed=data.get("completed", False),
        due_date=task_schema.fields["due_date"].deserialize(data["due_date"]) if
data.get("due_date") else None,                                                         
        category_id=data.get("category_id")
    )                                                                                   
    db.session.add(task)
    db.session.commit()                                                                 
    
    notification_queued = False
    if task.due_date:
        now = datetime.now(timezone.utc)
        due = task.due_date.replace(tzinfo=timezone.utc)                                    
        diff = (due - now).total_seconds()
        if 0 < diff <= 86400:  # within 24 hours                                            
            try:    
                redis_conn = redis.from_url(os.environ.get("REDIS_URL","redis://localhost:6379"))                                                              
                q = Queue(connection=redis_conn)
                q.enqueue(send_due_date_notification, task.id, task.title)                  
                notification_queued = True                                                  
            except Exception:
                pass  # Redis unavailable in dev/test — fail silently                                  

    result = task_schema.dump(task)                                                     
    result["notification_queued"] = notification_queued
    return jsonify(result), 201

@tasks_bp.route("/tasks/<int:id>", methods=["PUT"])                                     
def update_task(id):
    task = Task.query.get(id)                                                           
    if task is None:                                                                    
        return jsonify({"error": "Task not found"}), 404                                
                                                                                        
    data = request.get_json()

    # partial=True allows subset updates without requiring all fields                                                             
    errors = task_schema.validate(data, partial=True)
    if errors:                                                                          
        return jsonify({"errors": errors}), 400
                                                                                        
    if data.get("category_id"):
        if not Category.query.get(data["category_id"]):
            return jsonify({"errors": {"category_id": ["Category not found"]}}), 400
                                                                                        
    for field in ["title", "description", "completed", "category_id"]:
        if field in data:                                                               
            setattr(task, field, data[field])
                                                                                        
    if "due_date" in data:
        task.due_date = task_schema.fields["due_date"].deserialize(data["due_date"]) if data["due_date"] else None

    db.session.commit()                                                                 
    return jsonify(task_schema.dump(task)), 200

@tasks_bp.route("/tasks/<int:id>", methods=["DELETE"])                                  
def delete_task(id):                                                                    
    task = Task.query.get(id)                                                           
    if task is None:                                                                    
        return jsonify({"error": "Task not found"}), 404                                
    db.session.delete(task)                                                             
    db.session.commit()                                                                 
    return jsonify({"message": "Task deleted successfully"}), 200    