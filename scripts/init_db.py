import sqlite3
import os

SCHEMA_FILE = os.path.join("database", "schema.sql")
DB_PATH = os.path.join("database", "cctv.db")


def init_database():
    if not os.path.exists(SCHEMA_FILE):
        print("Schema file not found:", SCHEMA_FILE)
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    with open(SCHEMA_FILE, "r") as f:
        schema_sql = f.read()
        cur.executescript(schema_sql)

    conn.commit()
    conn.close()
    print("Database initialized successfully:", DB_PATH)


if __name__ == "__main__":
    init_database()
