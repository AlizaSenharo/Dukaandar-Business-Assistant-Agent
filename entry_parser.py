from ai_service import extract_transaction

ALLOWED_TYPES = {
    "sale",
    "kharcha",
    "kharidari",
    "udhaar",
    "udhaar_wapsi"
}

ENTRY_FIELDS = [
    "type",
    "item",
    "quantity",
    "unit",
    "amount",
    "customer",
    "category",
    "supplier",
    "unit_cost",
    "date"
]


def validate_entry(entry):
    if not isinstance(entry, dict):
        raise ValueError("Each entry must be an object.")

    if entry.get("type") not in ALLOWED_TYPES:
        raise ValueError("Invalid transaction type.")

    clean_entry = {
        field: entry.get(field)
        for field in ENTRY_FIELDS
    }

    return clean_entry


def parse_entry(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("Please enter a transaction.")

    raw_text = text.strip()

    result = extract_transaction(raw_text)

    if not isinstance(result, dict):
        raise ValueError("Invalid parser response.")

    entries = result.get("entries")

    if not isinstance(entries, list) or not entries:
        raise ValueError("No valid transaction was identified.")

    clean_entries = [
        validate_entry(entry)
        for entry in entries
    ]

    return {
        "entries": clean_entries,
        "needs_follow_up": bool(
            result.get("needs_follow_up", False)
        ),
        "follow_up_question": result.get(
            "follow_up_question"
        ),
        "confidence": result.get("confidence", 0.0),
        "raw_text": raw_text
    }
