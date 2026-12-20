import sqlite3
import os
from datetime import datetime

# db/database.py ke hisaab se path - chahe kahan se chalao, db banegi
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "dukaan.db")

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

# 1. save_entry - ab 2 arguments leta hai, Amna ke frontend ke mutabiq
def save_entry(e, raw_text=""):
    init_db()
    conn = get_connection()
    # agar e me raw_text hai to wohi, warna alag se diya hua
    final_raw = e.get("raw_text") or raw_text or ""
    cur = conn.execute("""
        INSERT INTO entries
        (type, category, item, quantity, unit, amount, unit_cost, customer, supplier, date, raw_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        e.get("type"),
        e.get("category"),
        e.get("item"),
        e.get("quantity"),
        e.get("unit"),
        e.get("amount"),
        e.get("unit_cost"),
        e.get("customer"),
        e.get("supplier"),
        e.get("date"),
        final_raw,
        e.get("created_at", datetime.now().isoformat())
    ))
    entry_id = cur.lastrowid
    conn.commit()
    conn.close()
    print("SAVE OK")
    return entry_id

# 2. list_entries
def list_entries(type_filter=None, limit=200):
    init_db()
    conn = get_connection()
    if type_filter:
        rows = conn.execute("SELECT * FROM entries WHERE type=? ORDER BY id DESC LIMIT ?", (type_filter, limit)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM entries ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]

# 3. delete_entry
def delete_entry(entry_id):
    conn = get_connection()
    cur = conn.execute("DELETE FROM entries WHERE id=?", (entry_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0

# 4. update_entry
def update_entry(entry_id, e):
    conn = get_connection()
    cur = conn.execute("""
        UPDATE entries SET
        type=?, category=?, item=?, quantity=?, unit=?, amount=?,
        unit_cost=?, customer=?, supplier=?, date=?, raw_text=?
        WHERE id=?
    """, (
        e.get("type"), e.get("category"), e.get("item"),
        e.get("quantity"), e.get("unit"), e.get("amount"),
        e.get("unit_cost"), e.get("customer"), e.get("supplier"),
        e.get("date"), e.get("raw_text", ""), entry_id
    ))
    conn.commit()
    conn.close()
    return cur.rowcount > 0

# 5. today_summary
def today_summary():
    init_db()
    today = datetime.now().date().isoformat()
    conn = get_connection()
    # date column me kabhi full datetime bhi ho sakta hai, is liye LIKE use kiya
    row = conn.execute("""
        SELECT
        COALESCE(SUM(CASE WHEN type='sale' THEN amount ELSE 0 END), 0) as total_sales,
        COALESCE(SUM(CASE WHEN type='purchase' THEN amount ELSE 0 END), 0) as total_purchases,
        COUNT(*) as total_entries
        FROM entries WHERE date LIKE ?
    """, (f"{today}%",)).fetchone()
    conn.close()
    return {
        "date": today,
        "total_sales": row["total_sales"],
        "total_purchases": row["total_purchases"],
        "total_entries": row["total_entries"]
    }

# 6. customer_balance
def customer_balance(name):
    conn = get_connection()
    row = conn.execute("""
        SELECT COALESCE(SUM(CASE WHEN type='sale' THEN amount ELSE 0 END), 0) as sales,
        COALESCE(SUM(CASE WHEN type='payment' THEN amount ELSE 0 END), 0) as payments
        FROM entries WHERE customer=?
    """, (name,)).fetchone()
    conn.close()
    return float(row["sales"] - row["payments"])

# 7. all_balances
def all_balances():
    conn = get_connection()
    rows = conn.execute("""
        SELECT customer,
        COALESCE(SUM(CASE WHEN type='sale' THEN amount ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN type='payment' THEN amount ELSE 0 END), 0) as balance
        FROM entries WHERE customer IS NOT NULL AND customer != ''
        GROUP BY customer ORDER BY customer
    """).fetchall()
    conn.close()
    return [{"customer": r["customer"], "balance": float(r["balance"])} for r in rows]

# 8. stock_level
def stock_level(item):
    conn = get_connection()
    row = conn.execute("""
        SELECT COALESCE(SUM(CASE WHEN type='purchase' THEN quantity ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN type='sale' THEN quantity ELSE 0 END), 0) as stock
        FROM entries WHERE item=?
    """, (item,)).fetchone()
    conn.close()
    return float(row["stock"])

# 9. all_stock
def all_stock():
    conn = get_connection()
    rows = conn.execute("""
        SELECT item,
        COALESCE(SUM(CASE WHEN type='purchase' THEN quantity ELSE 0 END), 0) -
        COALESCE(SUM(CASE WHEN type='sale' THEN quantity ELSE 0 END), 0) as stock
        FROM entries WHERE item IS NOT NULL AND item != ''
        GROUP BY item ORDER BY item
    """).fetchall()
    conn.close()
    return [{"item": r["item"], "stock": float(r["stock"])} for r in rows]

# 10. has_purchases
def has_purchases(item):
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) as c FROM entries WHERE item=? AND type='purchase'", (item,)).fetchone()
    conn.close()
    return row["c"] > 0

# Purana function - taake kahin use ho raha ho to na toote
def get_all_entries():
    return list_entries(limit=1000)

if __name__ == "__main__":
    init_db()
    # Purana dukaan.db delete karke test karo to fresh test hoga
    eid = save_entry({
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
    }, raw_text="test entry")
    print("Saved id:", eid)
    print("list_entries:", list_entries())
    print("today_summary:", today_summary())
    print("customer_balance:", customer_balance("test"))
    print("all_balances:", all_balances())
    print("stock_level:", stock_level("cheeni"))
    print("all_stock:", all_stock())
    print("has_purchases:", has_purchases("cheeni"))
    print("update test:", update_entry(eid, {"type":"sale","category":"kirana","item":"cheeni","quantity":3,"unit":"kg","amount":450,"unit_cost":140,"customer":"test","supplier":"","date":"2026-12-20","raw_text":"updated"}))
    print("delete test:", delete_entry(eid))
    print("ALL TESTS DONE")