from app import db
from datetime import datetime, timedelta

class OTP(db.Model):
    __tablename__ = 'otps'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    otp_code = db.Column(db.String(6), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, email, otp_code):
        self.email = email
        self.otp_code = otp_code
        self.expires_at = datetime.utcnow() + timedelta(minutes=10)
    
    def is_valid(self):
        return not self.is_verified and datetime.utcnow() < self.expires_at