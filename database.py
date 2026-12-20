import sqlite3
import json
from datetime import datetime

DB_NAME = "dukaan.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            item TEXT,
            unit_cost Real,
            quantity REAL,
            unit TEXT,
            amount REAL,
            customer TEXT,
            supplier TEXT,
            date TEXT,
            raw_text TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("Database ready!")

def save_entry(entry):
    conn = get_connection()
    conn.execute("""
        INSERT INTO entries 
        (type, item, quantity, unit, amount, unit_cost, customer, supplier, date, raw_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?,)
    """, (
        entry.get("type"),
        entry.get("item"),
        entry.get("quantity"),
        entry.get("unit"),
        entry.get("amount"),
        entry.get("unit_cost"),
        entry.get("customer"),
        entry.get("supplier"),
        entry.get("date"),
        entry.get("raw_text"),
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()
    return True

def get_all_entries():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM entries ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_entries_as_json():
    entries = get_all_entries()
    return json.dumps(entries, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    init_db()
    print("Test: Database ban gayi!")