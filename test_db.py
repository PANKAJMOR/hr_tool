import psycopg2
from config import Config

try:
    # Connect to database
    conn = psycopg2.connect(
        host=Config.DATABASE_HOST,
        port=Config.DATABASE_PORT,
        database=Config.DATABASE_NAME,
        user=Config.DATABASE_USER,
        password=Config.DATABASE_PASSWORD
    )
    
    cursor = conn.cursor()
    
    # Test query - list all tables
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
    """)
    
    tables = cursor.fetchall()
    
    print("✅ Database connection successful!")
    print("\n📋 Tables in database:")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Test insert and select
    cursor.execute("""
        INSERT INTO employees (email, full_name, employee_code, department)
        VALUES (%s, %s, %s, %s)
        RETURNING id, email, full_name
    """, ('test@example.com', 'Test User', 'EMP001', 'IT'))
    
    result = cursor.fetchone()
    conn.commit()
    
    print("\n✅ Test insert successful!")
    print(f"  ID: {result[0]}, Email: {result[1]}, Name: {result[2]}")
    
    # Clean up test data
    cursor.execute("DELETE FROM employees WHERE email = %s", ('test@example.com',))
    conn.commit()
    
    cursor.close()
    conn.close()
    
    print("\n✅ All tests passed! Database is ready.")
    
except Exception as e:
    print(f"❌ Error: {e}")