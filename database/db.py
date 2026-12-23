
import sqlite3
from pathlib import Path

# Database file location
DB_NAME = Path("data/freshcheck.db")


# Connect to the database
def connect_db():
    DB_NAME.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_NAME)


# Create the required database tables
def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            quantity REAL,
            unit TEXT,
            expiry_date TEXT
        )
    """)

    conn.commit()
    conn.close()
