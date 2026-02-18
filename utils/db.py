import sqlite3
from config import Config

# PostgreSQL import (optional - only if using PostgreSQL)
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False

def get_db_connection():
    """Get database connection based on config"""
    if Config.DATABASE_TYPE == 'sqlite':
        conn = sqlite3.connect(Config.SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row  # Return dict-like rows
        return conn
    elif Config.DATABASE_TYPE == 'postgresql':
        if not POSTGRES_AVAILABLE:
            raise Exception("psycopg2 not installed. Run: pip install psycopg2-binary")
        return psycopg2.connect(
            host=Config.POSTGRES_HOST,
            port=Config.POSTGRES_PORT,
            database=Config.POSTGRES_DB,
            user=Config.POSTGRES_USER,
            password=Config.POSTGRES_PASSWORD
        )
    else:
        raise Exception(f"Unknown DATABASE_TYPE: {Config.DATABASE_TYPE}")

def convert_params(query, params):
    """Convert PostgreSQL %s placeholders to SQLite ? placeholders"""
    if Config.DATABASE_TYPE == 'sqlite' and params:
        query = query.replace('%s', '?')
    return query, params

def execute_query(query, params=None, fetch=False):
    """Execute query with automatic cursor type handling"""
    conn = get_db_connection()
    
    if Config.DATABASE_TYPE == 'postgresql':
        cursor = conn.cursor(cursor_factory=RealDictCursor)
    else:
        cursor = conn.cursor()
    
    # Convert placeholders for SQLite
    query, params = convert_params(query, params)
    
    try:
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
            # Convert sqlite3.Row to dict
            if Config.DATABASE_TYPE == 'sqlite':
                result = [dict(row) for row in result]
            conn.commit()
            conn.close()
            return result
        else:
            conn.commit()
            conn.close()
            return True
    except Exception as e:
        conn.rollback()
        conn.close()
        raise e

def execute_single(query, params=None, commit=False):
    """Execute query returning single row"""
    conn = get_db_connection()
    
    if Config.DATABASE_TYPE == 'postgresql':
        cursor = conn.cursor(cursor_factory=RealDictCursor)
    else:
        cursor = conn.cursor()
    
    # Convert placeholders for SQLite
    query, params = convert_params(query, params)
    
    try:
        cursor.execute(query, params or ())
        result = cursor.fetchone()
        
        # Convert sqlite3.Row to dict
        if result and Config.DATABASE_TYPE == 'sqlite':
            result = dict(result)
        
        if commit:
            conn.commit()
        conn.close()
        return result
    except Exception as e:
        conn.rollback()
        conn.close()
        raise e