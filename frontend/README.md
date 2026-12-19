# Dukaandar Frontend (Streamlit): initial version

Run:  `pip install -r requirements.txt` then `streamlit run app.py`

Files
- `app.py`: UI (entry box, confirmation cards, follow-ups/warnings, Today, Ledger, Udhaar, Stock)
- `parser_adapter.py`: uses the **mock parser** by default. For Sawaira's real parser run:
  `PARSER_TARGET="her_module:parse_message" streamlit run app.py`
  (returns a dict with `entries`, a list, a single dict, or None; the adapter wraps all of these)
- `db.py`: TEMPORARY SQLite layer. Momina: replace the function bodies, keep the names:
  `save_entry, list_entries, delete_entry, today_summary, customer_balance, all_balances, stock_level, all_stock`

Entry JSON the UI expects: type, item, quantity, unit, amount, customer, needs_followup, followup_question, warnings.
Nothing is saved until the shopkeeper taps Confirm.

Done: edit and delete of saved entries (Ledger tab), right-to-left display for Urdu text input.
Not done yet: voice input, Urdu-script parsing (depends on Sawaira's parser), real backend/AI hookup.

Push to GitHub
    git init && git add . && git commit -m "Initial Streamlit frontend"
    git branch -M main
    git remote add origin <repo-url>
    git push -u origin main
(if the team repo already exists: clone it, copy these files in a `frontend/` folder, commit, push)
