import os
from datetime import timedelta

class Config:
    # ===== DATABASE SELECTOR =====
    DATABASE_TYPE = os.getenv('DATABASE_TYPE', 'sqlite')  # 'sqlite' or 'postgresql'
    
    # PostgreSQL Configuration
    POSTGRES_HOST = os.getenv('DB_HOST', 'localhost')
    POSTGRES_PORT = os.getenv('DB_PORT', '5432')
    POSTGRES_DB = os.getenv('DB_NAME', 'nomination_system')
    POSTGRES_USER = os.getenv('DB_USER', 'nomination_admin')
    POSTGRES_PASSWORD = os.getenv('DB_PASSWORD', 'your_secure_password')
    
    POSTGRES_URI = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    
    # SQLite Configuration
    SQLITE_DB_PATH = os.getenv('SQLITE_DB_PATH', 'nomination_system.db')
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    
    # OTP
    OTP_EXPIRY_MINUTES = 10
    
    # Email
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USER = os.getenv('SMTP_USER', 'morepanky2004@gmail.com')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', 'flbo ydtk ogvu komd')
    SMTP_FROM_EMAIL = os.getenv('SMTP_FROM_EMAIL', 'noreply@company.com')
    
    # Admin credentials (default)
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin123'