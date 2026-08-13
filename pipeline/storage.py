import sqlite3
from datetime import datetime
from pipeline.models import DB_PATH

def save(clean_records):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for r in clean_records:
        cursor.execute("""
            INSERT OR IGNORE INTO people
            (name, phone, email, date, city, education_level, field_of_interest, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            r["name"], r["phone"], r["email"], r["date"],
            r["city"], r["education_level"], r["field_of_interest"], r["status"]
        ))

    conn.commit()
    conn.close()

def save_import_log(source, rows_in, rows_clean, rows_rejected):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO import_log (run_timestamp, source, rows_in, rows_clean, rows_rejected)
        VALUES (?, ?, ?, ?, ?)
    """, (datetime.now().isoformat(), source, rows_in, rows_clean, rows_rejected))

    conn.commit()
    conn.close()

def get_summary(start_date=None, end_date=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if start_date and end_date:
        cursor.execute("""
            SELECT status, COUNT(*) FROM people
            WHERE date BETWEEN ? AND ?
            GROUP BY status
        """, (start_date, end_date))
    else:
        cursor.execute("SELECT status, COUNT(*) FROM people GROUP BY status")

    results = cursor.fetchall()
    conn.close()
    return results

def get_city_breakdown():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT city, COUNT(*) FROM people GROUP BY city ORDER BY COUNT(*) DESC")
    results = cursor.fetchall()
    conn.close()
    return results

def get_last_import_time():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT run_timestamp FROM import_log ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None