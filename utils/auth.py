from werkzeug.security import generate_password_hash, check_password_hash
import random
from datetime import datetime, timedelta
from utils.db import execute_query, execute_single

class AuthService:
    
    @staticmethod
    def hash_password(password):
        """Hash a password"""
        return generate_password_hash(password)
    
    @staticmethod
    def verify_password(password, password_hash):
        """Verify a password against hash"""
        return check_password_hash(password_hash, password)
    
    @staticmethod
    def generate_otp():
        """Generate 6-digit OTP"""
        return str(random.randint(100000, 999999))
    
    @staticmethod
    def create_otp(email):
        """Create OTP for email verification"""
        otp_code = AuthService.generate_otp()
        expires_at = datetime.now() + timedelta(minutes=10)
        
        query = """
            INSERT INTO otp_verification (email, otp_code, expires_at)
            VALUES (%s, %s, %s)
            RETURNING id, otp_code
        """
        result = execute_single(query, (email, otp_code, expires_at), commit=True)
        return result['otp_code'] if result else None
    
    @staticmethod
    def verify_otp(email, otp_code):
        """Verify OTP code"""
        query = """
            SELECT id, expires_at, is_used 
            FROM otp_verification 
            WHERE email = %s AND otp_code = %s
            ORDER BY created_at DESC
            LIMIT 1
        """
        result = execute_single(query, (email, otp_code))
        
        if not result:
            return False
        
        if result['is_used']:
            return False
        
        if datetime.now() > result['expires_at']:
            return False
        
        # Mark OTP as used
        update_query = "UPDATE otp_verification SET is_used = TRUE WHERE id = %s"
        execute_query(update_query, (result['id'],))
        
        return True
    
    @staticmethod
    def verify_admin(username, password):
        """Verify admin credentials"""
        query = "SELECT id, username, password_hash FROM admin WHERE username = %s"
        admin = execute_single(query, (username,))
        
        if not admin:
            return None
        
        if AuthService.verify_password(password, admin['password_hash']):
            return {'id': admin['id'], 'username': admin['username'], 'role': 'admin'}
        
        return None
    
    @staticmethod
    def verify_hr(username, password):
        """Verify HR credentials"""
        query = """
            SELECT id, username, email, password_hash, is_active 
            FROM hr_users 
            WHERE username = %s
        """
        hr_user = execute_single(query, (username,))
        
        if not hr_user:
            return None
        
        if not hr_user['is_active']:
            return None
        
        if AuthService.verify_password(password, hr_user['password_hash']):
            return {
                'id': hr_user['id'], 
                'username': hr_user['username'],
                'email': hr_user['email'],
                'role': 'hr'
            }
        
        return None
    
    @staticmethod
    def verify_employee_email(email):
        """Check if employee email exists in master list"""
        query = "SELECT id, email, full_name FROM employees WHERE email = %s"
        employee = execute_single(query, (email,))
        return employee