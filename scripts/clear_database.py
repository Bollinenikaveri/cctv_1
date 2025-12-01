"""
Clear all data from database - removes all static/sample data
Run this to ensure dashboard starts empty
"""
import sqlite3
import os

# Path to database
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "cctv.db")

def clear_all_data():
    """Delete all records from all tables"""
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Get all tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = cur.fetchall()
    
    print(f"Found {len(tables)} tables")
    
    # Delete all data from each table
    for (table_name,) in tables:
        try:
            cur.execute(f"DELETE FROM {table_name}")
            count = cur.rowcount
            print(f"  Deleted {count} rows from {table_name}")
        except Exception as e:
            print(f"  Error clearing {table_name}: {e}")
    
    # Reset auto-increment sequences
    cur.execute("DELETE FROM sqlite_sequence")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Database cleared successfully!")
    print("Dashboard will now start empty until data is uploaded.")

if __name__ == "__main__":
    clear_all_data()
