from utils.db import execute_query

# Insert Admin
execute_query("""
    INSERT INTO admin (username, password_hash) 
    VALUES ('admin', 'scrypt:32768:8:1$hfreXN7CeM4jtQRW$b499a98923c17dee99d910c3546aaf788e1df75fbf480c3866c7d4a62ed0451c3ae69f8c193df3d2a4ff341f3d8d4482acb0a5e94e369d67897d7c60df794144')
""")
print("✅ Admin inserted")

# Insert HR User
execute_query("""
    INSERT INTO hr_users (username, email, password_hash, is_active)
    VALUES ('hr_test', 'hr@company.com', 'scrypt:32768:8:1$hfreXN7CeM4jtQRW$b499a98923c17dee99d910c3546aaf788e1df75fbf480c3866c7d4a62ed0451c3ae69f8c193df3d2a4ff341f3d8d4482acb0a5e94e369d67897d7c60df794144', 1)
""")
print("✅ HR user inserted")

# Insert Employee
execute_query("""
    INSERT INTO employees (email, full_name, employee_code, department)
    VALUES ('finance6737@gmail.com', 'Test Employee', 'EMP001', 'IT')
""")
print("✅ Employee inserted")

print("\n✅ All demo data inserted successfully!")
print("\nLogin credentials:")
print("Admin: admin / admin123")
print("HR: hr_test / hr123")
print("Employee: finance6737@gmail.com (OTP)")