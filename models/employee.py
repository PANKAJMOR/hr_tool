from app import db
from datetime import datetime

class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    Oats_id = db.Column(db.String(50), unique=True, nullable=False)
    department = db.Column(db.String(100))
    contact_number = db.Column(db.String(20))
    is_form_filled = db.Column(db.Boolean, default=False)
    edit_allowed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)