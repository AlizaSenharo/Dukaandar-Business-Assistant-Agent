
from entry_parser import parse_entry


def check_missing_information(entry):
    transaction_type = entry["type"]
    missing = []

    if transaction_type == "unknown":
        missing.append("transaction_type")
        return missing

    if entry["amount"] is None:
        missing.append("amount")

    if transaction_type in {
        "sale",
        "kharidari",
        "udhaar"
    }:
        if not entry["item"]:
            missing.append("item")

        if entry["quantity"] is None:
            missing.append("quantity")

    if transaction_type in {
        "udhaar",
        "udhaar_wapsi"
    }:
        if not entry["customer"]:
            missing.append("customer")

    return missing


def make_follow_up_question(missing):
    questions = {
        "transaction_type": "Ye kis tarah ki transaction hai?",
        "amount": "Is transaction ki total amount kitni hai?",
        "item": "Kaunsi item thi?",
        "quantity": "Kitni quantity thi?",
        "customer": "Customer ka naam kya hai?"
    }

    return " ".join(
        questions[field]
        for field in missing
    )


def process_entry(user_text):
    result = parse_entry(user_text)

    followup_questions = []
    has_missing_information = False

    for index, entry in enumerate(result["entries"], start=1):
        missing = check_missing_information(entry)

        if missing:
            has_missing_information = True

            question = make_follow_up_question(missing)

            followup_questions.append(
                f"Entry {index}: {question}"
            )

    ai_needs_followup = result["needs_followup"]

    if has_missing_information or ai_needs_followup:
        result["needs_followup"] = True

        if followup_questions:
            result["followup_question"] = " ".join(
                followup_questions
            )

        result["ready_for_confirmation"] = False

    else:
        result["needs_followup"] = False
        result["followup_question"] = None
        result["ready_for_confirmation"] = True

    return result


def confirm_entry(result, confirmed):
    if result.get("needs_followup"):
        return {
            "status": "incomplete",
            "message": "Please provide missing information."
        }

    if not result.get("ready_for_confirmation"):
        return {
            "status": "not_ready",
            "message": "Transaction is not ready for confirmation."
        }

    if not confirmed:
        return {
            "status": "cancelled",
            "message": "Transaction was not saved."
        }

    return {
        "status": "confirmed",
        "message": "Transaction is confirmed and ready for backend saving.",
        "data": result
    }
