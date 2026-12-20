
from ai_service import extract_transaction


ALLOWED_TYPES = {
    "sale",
    "kharcha",
    "kharidari",
    "udhaar",
    "udhaar_wapsi",
    "unknown"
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
    "date",
    "needs_followup",
    "followup_question",
    "warnings"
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

    if not isinstance(clean_entry["warnings"], list):
        clean_entry["warnings"] = []

    clean_entry["needs_followup"] = bool(
        clean_entry["needs_followup"]
    )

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

    # Accept both old and agreed field names from AI.
    needs_followup = result.get(
        "needs_followup",
        result.get("needs_follow_up", False)
    )

    followup_question = result.get(
        "followup_question",
        result.get("follow_up_question")
    )

    return {
        "entries": clean_entries,
        "needs_followup": bool(needs_followup),
        "followup_question": followup_question,
        "confidence": result.get("confidence", 0.0),
        "raw_text": raw_text
    }


# Compatibility with QA scripts and other modules.
def parse_message(text: str) -> dict:
    return parse_entry(text)


def validate_parser_output(result: dict) -> bool:
    if not isinstance(result, dict):
        return False

    if not isinstance(result.get("entries"), list):
        return False

    try:
        for entry in result["entries"]:
            validate_entry(entry)
    except ValueError:
        return False

    return True
