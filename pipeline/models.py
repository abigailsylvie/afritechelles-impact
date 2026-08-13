import sqlite3

DB_PATH = "ngo_data.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS people (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE,
            email TEXT,
            date TEXT,
            city TEXT,
            education_level TEXT,
            field_of_interest TEXT,
            status TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS import_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_timestamp TEXT,
            source TEXT,
            rows_in INTEGER,
            rows_clean INTEGER,
            rows_rejected INTEGER
        )
    """)

    conn.commit()
    conn.close()