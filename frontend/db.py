"""Temporary SQLite layer for the frontend. Momina: replace the bodies with the real backend,
keeping these function names/signatures so app.py does not change."""
import sqlite3, datetime as dt, os

DB = os.environ.get("DUKAANDAR_DB", "dukaandar_frontend.db")

def _conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS entries(
        id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, type TEXT, item TEXT,
        quantity REAL, unit TEXT, amount REAL, customer TEXT, raw_text TEXT)""")
    return c

def save_entry(e, raw_text=""):
    with _conn() as c:
        c.execute("INSERT INTO entries(created,type,item,quantity,unit,amount,customer,raw_text) VALUES(?,?,?,?,?,?,?,?)",
                  (dt.datetime.now().isoformat(timespec="seconds"), e["type"], e.get("item"), e.get("quantity"),
                   e.get("unit"), e.get("amount"), e.get("customer"), raw_text))

def list_entries(type_filter=None, limit=200):
    q, a = "SELECT * FROM entries", []
    if type_filter and type_filter != "all":
        q += " WHERE type=?"; a.append(type_filter)
    q += " ORDER BY id DESC LIMIT ?"; a.append(limit)
    with _conn() as c:
        return [dict(r) for r in c.execute(q, a)]

def delete_entry(entry_id):
    with _conn() as c:
        c.execute("DELETE FROM entries WHERE id=?", (entry_id,))

def today_summary():
    today = dt.date.today().isoformat()
    with _conn() as c:
        rows = c.execute("SELECT type, COALESCE(SUM(amount),0) s FROM entries WHERE created LIKE ? GROUP BY type",
                         (today + "%",)).fetchall()
    s = {r["type"]: r["s"] for r in rows}
    return {k: s.get(k, 0) for k in ("sale", "kharcha", "udhaar", "udhaar_wapsi", "kharidari")}

def customer_balance(name):
    with _conn() as c:
        g = c.execute("SELECT COALESCE(SUM(amount),0) FROM entries WHERE type='udhaar' AND lower(customer)=lower(?)", (name,)).fetchone()[0]
        p = c.execute("SELECT COALESCE(SUM(amount),0) FROM entries WHERE type='udhaar_wapsi' AND lower(customer)=lower(?)", (name,)).fetchone()[0]
    return g - p

def all_balances():
    with _conn() as c:
        names = [r[0] for r in c.execute("SELECT DISTINCT customer FROM entries WHERE customer IS NOT NULL")]
    return {n: customer_balance(n) for n in names}

def stock_level(item):
    with _conn() as c:
        b = c.execute("SELECT COALESCE(SUM(quantity),0) FROM entries WHERE type='kharidari' AND lower(item)=lower(?)", (item,)).fetchone()[0]
        s = c.execute("SELECT COALESCE(SUM(quantity),0) FROM entries WHERE type IN ('sale','udhaar') AND lower(item)=lower(?)", (item,)).fetchone()[0]
    return b - s

def all_stock():
    with _conn() as c:
        items = [r[0] for r in c.execute("SELECT DISTINCT item FROM entries WHERE item IS NOT NULL AND quantity IS NOT NULL")]
    return {i: stock_level(i) for i in items}

def has_purchases(item):
    with _conn() as c:
        return c.execute("SELECT COUNT(*) FROM entries WHERE type='kharidari' AND lower(item)=lower(?)", (item,)).fetchone()[0] > 0

def update_entry(entry_id, e):
    with _conn() as c:
        c.execute("UPDATE entries SET item=?, quantity=?, unit=?, amount=?, customer=? WHERE id=?",
                  (e.get("item"), e.get("quantity"), e.get("unit"), e.get("amount"), e.get("customer"), entry_id))
