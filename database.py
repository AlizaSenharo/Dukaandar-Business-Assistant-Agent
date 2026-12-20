import sqlite3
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
            category TEXT,
            item TEXT,
            quantity REAL,
            unit TEXT,
            amount REAL,
            unit_cost REAL,
            customer TEXT,
            supplier TEXT,
            date TEXT,
            raw_text TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("Database ban gayi!")

def save_entry(entry):
    conn = get_connection()
    conn.execute("""
        INSERT INTO entries
        (type, category, item, quantity, unit, amount, unit_cost, customer, supplier, date, raw_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        entry.get("type"),
        entry.get("category"),
        entry.get("item"),
        entry.get("quantity"),
        entry.get("unit"),
        entry.get("amount"),
        entry.get("unit_cost"),
        entry.get("customer"),
        entry.get("supplier"),
        entry.get("date"),
        entry.get("raw_text"),
        entry.get("created_at", datetime.now().isoformat())
    ))
    conn.commit()
    conn.close()
    print("SAVE OK")

def get_all_entries():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM entries ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_db()
    save_entry({
        "type": "sale",
        "category": "kirana",
        "item": "cheeni",
        "quantity": 2,
        "unit": "kg",
        "amount": 300,
        "unit_cost": 140,
        "customer": "test",
        "supplier": "",
        "date": "2026-12-20",
        "raw_text": "test entry"
    })
    print("Test: Database ban gayi!")
    print(get_all_entries())
