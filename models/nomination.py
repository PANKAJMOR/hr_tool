from app import db
from datetime import datetime

class Nomination(db.Model):
    __tablename__ = 'nominations'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    section_type = db.Column(db.String(50), nullable=False)
    nominee_name = db.Column(db.String(255), nullable=False)
    relationship = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    percentage_share = db.Column(db.Float, nullable=False)
    email = db.Column(db.String(255), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)