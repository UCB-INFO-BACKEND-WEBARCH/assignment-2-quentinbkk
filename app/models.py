from app import db
from datetime import datetime

# Category must be defined before Task due to the foreign key relationship    
class Category(db.Model):                                                                         
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)                                                  
    name = db.Column(db.String(50), nullable=False, unique=True)
    color = db.Column(db.String(7), nullable=True)                                                
    tasks = db.relationship("Task", backref="category", lazy=True)

# onupdate ensures updated_at is refreshed automatically on any change
class Task(db.Model):
    __tablename__ = "tasks"                                                                       
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False)                                              
    due_date = db.Column(db.DateTime, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)            
    created_at = db.Column(db.DateTime, default=datetime.utcnow)                                  
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)