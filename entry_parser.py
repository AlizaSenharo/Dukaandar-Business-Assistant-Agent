from ai_service import extract_transaction


ALLOWED_TYPES = {
    "sale",
    "kharcha",
    "kharidari",
    "udhaar",
    "udhaar_wapsi",
    "unknown",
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
    "warnings",
]


class ParserValidationError(ValueError):
    pass


def validate_entry(entry):
    if not isinstance(entry, dict):
        raise ParserValidationError(
            "Each entry must be an object."
        )

    transaction_type = entry.get("type")

    if transaction_type not in ALLOWED_TYPES:
        raise ParserValidationError(
            "Invalid transaction type."
        )

    clean = {
        field: entry.get(field)
        for field in ENTRY_FIELDS
    }

    for field in ("quantity", "amount", "unit_cost"):
        value = clean[field]

        if value is not None:
            if isinstance(value, bool):
                raise ParserValidationError(
                    field + " must be a number or null."
                )

            if not isinstance(value, (int, float)):
                raise ParserValidationError(
                    field + " must be a number or null."
                )

            if value < 0:
                raise ParserValidationError(
                    field + " cannot be negative."
                )

    if not isinstance(clean["needs_followup"], bool):
        raise ParserValidationError(
            "needs_followup must be true or false."
        )

    question = clean["followup_question"]

    if question is not None and not isinstance(question, str):
        raise ParserValidationError(
            "followup_question must be text or null."
        )

    warnings = clean["warnings"]

    if not isinstance(warnings, list):
        raise ParserValidationError(
            "warnings must be a list."
        )

    if not all(isinstance(item, str) for item in warnings):
        raise ParserValidationError(
            "Every warning must be text."
        )

    return clean


def validate_parser_output(data, original_text=""):
    if not isinstance(data, dict):
        raise ParserValidationError(
            "Parser output must be an object."
        )

    entries = data.get("entries")

    if not isinstance(entries, list) or not entries:
        raise ParserValidationError(
            "entries must be a non-empty list."
        )

    clean_entries = [
        validate_entry(entry)
        for entry in entries
    ]

    raw_text = data.get("raw_text", original_text)

    if not isinstance(raw_text, str):
        raise ParserValidationError(
            "raw_text must be text."
        )

    return {
        "entries": clean_entries,
        "raw_text": raw_text or original_text,
    }


def parse_message(raw_text):
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise ValueError("Please enter a transaction.")

    result = extract_transaction(raw_text)

    return validate_parser_output(result, raw_text)


# Compatibility alias for older code
def parse_entry(raw_text):
    return parse_message(raw_text)
