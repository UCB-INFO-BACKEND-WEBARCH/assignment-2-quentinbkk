from flask import Blueprint, request, jsonify                                           
from app import db
from app.models import Category, Task                                                   
from app.schemas import CategorySchema, TaskSchema                                      
                                                                                        
categories_bp = Blueprint("categories", __name__)                                       
category_schema = CategorySchema()                                                      
categories_schema = CategorySchema(many=True)                                           

@categories_bp.route("/categories", methods=["GET"])                                    
def get_categories():
    categories = Category.query.all()
    result = []
    for cat in categories:
        data = category_schema.dump(cat)
        data["task_count"] = len(cat.tasks)                                             
        result.append(data)
    
    return jsonify({"categories": result}), 200

@categories_bp.route("/categories/<int:id>", methods=["GET"])                           
def get_category(id):                                                                   
    cat = Category.query.get(id)                                                        
    if cat is None:                                                                     
        return jsonify({"error": "Category not found"}), 404                            
    data = category_schema.dump(cat)                                                    
    data["tasks"] = [{"id": t.id, "title": t.title, "completed": t.completed} for t in
cat.tasks]                                                                              
    return jsonify(data), 200

@categories_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json()
    errors = category_schema.validate(data)
    if errors:                                                                          
        return jsonify({"errors": errors}), 400
    # Uniqueness check done manually since Marshmallow doesn't have DB access  
    if Category.query.filter_by(name=data["name"]).first():                             
        return jsonify({"errors": {"name": ["Category with this name already exists"]}}), 400                                                                        
                
    cat = Category(name=data["name"], color=data.get("color"))                          
    db.session.add(cat)
    db.session.commit()                                                                 
    return jsonify(category_schema.dump(cat)), 201


@categories_bp.route("/categories/<int:id>", methods=["DELETE"])                        
def delete_category(id):
    cat = Category.query.get(id)
    if cat is None:
        return jsonify({"error": "Category not found"}), 404
    
    # Prevent deletion if tasks are still assigned to this category    
    if cat.tasks:                                                                       
        return jsonify({"error": "Cannot delete category with existing tasks. Move or delete tasks first."}), 400
    db.session.delete(cat)                                                              
    db.session.commit()
    return jsonify({"message": "Category deleted"}), 200