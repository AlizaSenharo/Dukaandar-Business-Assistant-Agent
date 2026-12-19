import streamlit as st
import db, parser_adapter

st.set_page_config(page_title="Dukaandar", page_icon="🛒", layout="centered")
TITLES = {"sale": "Sale / Bikri", "kharcha": "Expense / Kharcha", "udhaar": "Credit given / Udhaar",
          "udhaar_wapsi": "Payment received / Udhaar wapsi", "kharidari": "Purchase / Kharidari", "unknown": "Not an entry"}
UNITS = ["", "kg", "L", "pkt", "dozen", "bottle"]
UNIT_ALIASES = {"kilo": "kg", "kilogram": "kg", "kgs": "kg", "litre": "L", "liter": "L", "ltr": "L", "l": "L",
                "packet": "pkt", "pkts": "pkt", "packets": "pkt", "dozen": "dozen", "darjan": "dozen", "bottles": "bottle"}
REQUIRED = {"sale": ["item", "amount"], "kharcha": ["amount"], "udhaar": ["customer", "amount"],
            "udhaar_wapsi": ["customer", "amount"], "kharidari": ["item", "amount"]}
EXAMPLES = ["aaj 5 kilo chawal 1200 mein beche", "bijli ka bill 3500 diya", "Ali ko 2 kilo cheeni udhaar di, 400 ki",
            "Ali ne 200 wapas diye", "10 kilo cheeni 1500 mein mangwai"]

st.markdown("""<style>
input, textarea { unicode-bidi: plaintext; }  /* Urdu script shows right-to-left, Roman Urdu stays left-to-right */
</style>""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("sid", 0); ss.setdefault("pending", []); ss.setdefault("raw", ""); ss.setdefault("msg", "")

def add_warnings(e):
    w = list(e.get("warnings") or [])
    if e["type"] == "udhaar_wapsi" and e.get("customer") and e.get("amount"):
        bal = db.customer_balance(e["customer"])
        if e["amount"] > bal:
            w.append(f"{e['customer']} owes only Rs. {bal:,.0f}, but Rs. {e['amount']:,.0f} received.")
    if e["type"] in ("sale", "udhaar") and e.get("item") and e.get("quantity") and db.has_purchases(e["item"]):
        stock = db.stock_level(e["item"])
        if e["quantity"] > stock:
            w.append(f"Only {stock:g} {e.get('unit') or ''} of {e['item']} in stock; this makes stock negative.")
    return w

def submit(text):
    res = parser_adapter.parse(text)
    ss.raw = text
    ss.sid += 1
    ss.pending = res["entries"]
    for n, e in enumerate(ss.pending):
        e["_uid"] = f"{ss.sid}_{n}"
        e.setdefault("type", "unknown")
        for f in ("item", "quantity", "unit", "amount", "customer"):
            e.setdefault(f, None)
        e["unit"] = UNIT_ALIASES.get(str(e["unit"]).lower(), e["unit"]) if e["unit"] else None
    ss.msg = ""

def card(i, e):
    k = e["_uid"]
    with st.container(border=True):
        st.subheader(TITLES.get(e["type"], e["type"]))
        if e["type"] == "unknown":
            st.info("Yeh entry nahi lagti. Try: *aaj 5 kilo chawal 1200 mein beche*")
            if st.button("Dismiss", key=f"d{k}"): ss.pending.pop(i); st.rerun()
            return
        c1, c2 = st.columns(2)
        e["item"] = c1.text_input("Item", e.get("item") or "", key=f"item{k}") or None
        e["customer"] = c2.text_input("Customer", e.get("customer") or "", key=f"cust{k}") or None
        c3, c4, c5 = st.columns([1, 1, 1])
        q = c3.number_input("Quantity", value=float(e.get("quantity") or 0), min_value=0.0, key=f"q{k}")
        e["quantity"] = q or None
        u = e.get("unit") or ""
        opts = UNITS if u in UNITS else UNITS + [u]
        e["unit"] = c4.selectbox("Unit", opts, index=opts.index(u), key=f"u{k}") or None
        a = c5.number_input("Amount (Rs.)", value=float(e.get("amount") or 0), min_value=0.0, key=f"a{k}")
        e["amount"] = a or None
        if e.get("needs_followup") and e.get("followup_question"):
            st.warning(e["followup_question"] + " Fill it in above.")
        missing = [f for f in REQUIRED.get(e["type"], []) if not e.get(f)]
        for w in list(dict.fromkeys((e.get("warnings") or []) + add_warnings({**e, "warnings": []}))):
            st.warning("⚠️ " + w)
        if missing:
            st.error("Required: " + ", ".join(missing))
        b1, b2 = st.columns(2)
        if b1.button("✅ Confirm", key=f"ok{k}", disabled=bool(missing)):
            db.save_entry(e, ss.raw); ss.pending.pop(i); ss.msg = "Saved ✔"; st.rerun()
        if b2.button("✖ Cancel", key=f"no{k}"):
            ss.pending.pop(i); st.rerun()

st.title("🛒 Dukaandar")
t_entry, t_sum, t_ledger, t_udhaar, t_stock = st.tabs(["Entry", "Today", "Ledger", "Udhaar", "Stock"])

with t_entry:
    with st.form("entry_form", clear_on_submit=True):
        text = st.text_input("Kya hua? (type your entry)", placeholder="aaj 5 kilo chawal 1200 mein beche")
        sent = st.form_submit_button("Submit", type="primary")
    if sent and text.strip():
        submit(text.strip()); st.rerun()
    st.caption("Examples:")
    cols = st.columns(len(EXAMPLES))
    for c, ex in zip(cols, EXAMPLES):
        if c.button(ex[:16] + "…", help=ex, key="ex" + ex):
            submit(ex); st.rerun()
    if ss.msg: st.success(ss.msg)
    if ss.pending:
        st.caption(f"Understood from: “{ss.raw}”")
    for i, e in enumerate(list(ss.pending)):
        card(i, e)

with t_sum:
    s = db.today_summary()
    a, b = st.columns(2)
    a.metric("Sales", f"Rs. {s['sale']:,.0f}"); b.metric("Expenses", f"Rs. {s['kharcha']:,.0f}")
    c, d = st.columns(2)
    c.metric("Udhaar given", f"Rs. {s['udhaar']:,.0f}"); d.metric("Udhaar received", f"Rs. {s['udhaar_wapsi']:,.0f}")
    st.metric("Purchases", f"Rs. {s['kharidari']:,.0f}")
    st.metric("Rough balance (sales - expenses - purchases)", f"Rs. {s['sale'] - s['kharcha'] - s['kharidari']:,.0f}")

with t_ledger:
    f = st.selectbox("Filter", ["all", "sale", "kharcha", "udhaar", "udhaar_wapsi", "kharidari"])
    for r in db.list_entries(f):
        with st.container(border=True):
            st.write(f"**{TITLES.get(r['type'], r['type'])}** · Rs. {r['amount'] or 0:,.0f}"
                     + (f" · {r['quantity']:g} {r['unit'] or ''} {r['item'] or ''}" if r["quantity"] else (f" · {r['item']}" if r["item"] else ""))
                     + (f" · {r['customer']}" if r["customer"] else ""))
            st.caption(r["created"])
            c1, c2 = st.columns(2)
            if c2.button("Delete", key=f"del{r['id']}"): db.delete_entry(r["id"]); st.rerun()
            with c1.expander("Edit"):
                k = r["id"]
                ed = {"item": st.text_input("Item", r["item"] or "", key=f"ei{k}") or None,
                      "customer": st.text_input("Customer", r["customer"] or "", key=f"ec{k}") or None,
                      "quantity": st.number_input("Quantity", value=float(r["quantity"] or 0), min_value=0.0, key=f"eq{k}") or None,
                      "unit": st.selectbox("Unit", UNITS, index=UNITS.index(r["unit"]) if r["unit"] in UNITS else 0, key=f"eu{k}") or None,
                      "amount": st.number_input("Amount (Rs.)", value=float(r["amount"] or 0), min_value=0.0, key=f"ea{k}") or None}
                if st.button("Save changes", key=f"es{k}"):
                    db.update_entry(k, ed); st.rerun()

with t_udhaar:
    bal = db.all_balances()
    if not bal: st.info("No udhaar yet.")
    for n, v in sorted(bal.items(), key=lambda x: -x[1]):
        st.write(f"**{n}**: Rs. {v:,.0f} " + ("(owes)" if v > 0 else "(clear)"))

with t_stock:
    stock = db.all_stock()
    if not stock: st.info("No stock data yet. Add purchases first.")
    for i, v in stock.items():
        (st.error if v < 0 else st.warning if v < 5 else st.write)(f"{i}: {v:g}")
