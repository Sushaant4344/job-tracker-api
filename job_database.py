import sqlite3

DB_Name = "jobs.db"

def get_db_connection():
    conn = sqlite3.connect(DB_Name)
    conn.row_factory = sqlite3.Row  # Access columns by name (e.g., row["company"])
    return conn

def initialize_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            company TEXT NOT NULL,
            location TEXT,
            source TEXT,
            date_posted TEXT,
            date_applied TEXT NOT NULL,
            response_date TEXT,
            status TEXT NOT NULL DEFAULT 'applied'
                CHECK (status IN ('applied', 'oa', 'interview', 'offer', 'rejected', 'ghosted'))
        )
    """)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    initialize_database()
    print("Database initialized!")
