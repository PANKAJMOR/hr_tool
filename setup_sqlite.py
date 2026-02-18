import sqlite3
from config import Config

def setup_sqlite():
    """Initialize SQLite database with schema"""
    print(f"Creating SQLite database: {Config.SQLITE_DB_PATH}")
    
    conn = sqlite3.connect(Config.SQLITE_DB_PATH)
    cursor = conn.cursor()
    
    # Read and execute schema
    with open('sqlite_schema.sql', 'r') as f:
        schema = f.read()
        cursor.executescript(schema)
    
    conn.commit()
    conn.close()
    
    print("✅ SQLite database created successfully!")
    print(f"   Location: {Config.SQLITE_DB_PATH}")

if __name__ == '__main__':
    setup_sqlite()