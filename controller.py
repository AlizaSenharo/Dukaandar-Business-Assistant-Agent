from entry_parser import parse_message


def find_missing_information(entry):
    transaction_type = entry.get("type")
    missing = []

    if transaction_type == "unknown":
        return missing

    if transaction_type == "kharcha":
        if entry.get("amount") is None:
            missing.append("amount")

    elif transaction_type == "sale":
        if entry.get("amount") is None:
            missing.append("amount")

    elif transaction_type == "kharidari":
        if not entry.get("item"):
            missing.append("item")

        if entry.get("amount") is None:
            missing.append("amount")

    elif transaction_type == "udhaar":
        if not entry.get("customer"):
            missing.append("customer")

        if entry.get("amount") is None:
            missing.append("amount")

    elif transaction_type == "udhaar_wapsi":
        if not entry.get("customer"):
            missing.append("customer")

        if entry.get("amount") is None:
            missing.append("amount")

    return missing


def process_entry(raw_text):
    parsed = parse_message(raw_text)

    if (
        len(parsed["entries"]) == 1
        and parsed["entries"][0]["type"] == "unknown"
    ):
        return {
            "status": "not_understood",
            "data": parsed,
            "message": (
                "I could not identify a shop transaction. "
                "Please try a sales, expense or credit example."
            ),
        }

    for index, entry in enumerate(parsed["entries"]):
        missing = find_missing_information(entry)

        if missing and not entry["needs_followup"]:
            entry["needs_followup"] = True
            entry["followup_question"] = (
                "Please provide: " + ", ".join(missing)
            )

    needs_followup = any(
        entry["needs_followup"]
        for entry in parsed["entries"]
    )

    return {
        "status": (
            "needs_followup"
            if needs_followup
            else "awaiting_confirmation"
        ),
        "data": parsed,
        "message": (
            "Please answer the follow-up question."
            if needs_followup
            else "Please review and confirm before saving."
        ),
    }


def confirm_entry(user_confirmation, parsed_data):
    answer = user_confirmation.strip().lower()

    if answer in {
        "yes", "y", "haan", "han", "ji", "confirm"
    }:
        return {
            "status": "confirmed",
            "data": parsed_data,
            "message": "Confirmed. Ready for database saving.",
        }

    if answer in {"no", "n", "nahi", "cancel"}:
        return {
            "status": "cancelled",
            "data": None,
            "message": "Entry cancelled. Nothing was saved.",
        }

    return {
        "status": "needs_confirmation",
        "data": parsed_data,
        "message": "Please reply yes or no.",
    }
