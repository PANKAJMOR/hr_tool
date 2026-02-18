from utils.auth import AuthService
from utils.db import execute_query, execute_single
from config import Config

def setup_admin():
    password_hash = AuthService.hash_password(Config.ADMIN_PASSWORD)
    
    # Check if admin exists
    existing = execute_single(
        "SELECT id FROM admin WHERE username = %s", 
        (Config.ADMIN_USERNAME,)
    )
    
    if existing:
        print("❌ Admin account already exists!")
        print("   Run this SQL to delete and recreate:")
        print("   DELETE FROM admin WHERE username = 'admin';")
        return
    
    # Use execute_query for INSERT (it always commits)
    try:
        execute_query(
            "INSERT INTO admin (username, password_hash) VALUES (%s, %s)",
            (Config.ADMIN_USERNAME, password_hash)
        )
        print(f"✅ Admin account created successfully!")
        print(f"   Username: {Config.ADMIN_USERNAME}")
        print(f"   Password: {Config.ADMIN_PASSWORD}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    setup_admin()