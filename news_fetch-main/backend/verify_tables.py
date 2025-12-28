"""
Verify Database Tables
Shows all tables and their structure
"""

import mysql.connector
from mysql.connector import Error
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("verify_tables")

def verify_tables():
    """Verify all tables exist and show their structure"""
    try:
        connection = mysql.connector.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_database
        )
        
        cursor = connection.cursor()
        
        print("=" * 60)
        print("Database Tables Verification")
        print("=" * 60)
        print(f"Database: {settings.mysql_database}")
        print("=" * 60)
        
        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\n[OK] Found {len(tables)} tables:\n")
        
        for i, (table_name,) in enumerate(tables, 1):
            print(f"{i}. {table_name}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"   Rows: {count}")
            
            # Get column count
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            print(f"   Columns: {len(columns)}")
            print()
        
        print("=" * 60)
        print("Table Details:")
        print("=" * 60)
        
        # Show structure of each table
        for (table_name,) in tables:
            print(f"\nTable: {table_name}")
            print("-" * 60)
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            
            print(f"{'Field':<25} {'Type':<20} {'Null':<8} {'Key':<8} {'Default'}")
            print("-" * 60)
            for col in columns:
                field, type_, null, key, default, extra = col
                default_str = str(default) if default is not None else "NULL"
                print(f"{field:<25} {type_:<20} {null:<8} {key:<8} {default_str}")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("[OK] All tables verified successfully!")
        print("=" * 60)
        
        return True
        
    except Error as e:
        print(f"\n[ERROR] Database error: {e}")
        return False

if __name__ == "__main__":
    verify_tables()

