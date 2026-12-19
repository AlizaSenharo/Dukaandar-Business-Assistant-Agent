from entry_parser import parse_entry


def check_missing_information(entry):
    transaction_type = entry["type"]
    missing = []

    # Every transaction needs an amount.
    if entry["amount"] is None:
        missing.append("amount")

    # These transaction types require item and quantity.
    if transaction_type in {
        "sale",
        "kharidari",
        "udhaar"
    }:
        if not entry["item"]:
            missing.append("item")

        if entry["quantity"] is None:
            missing.append("quantity")

    # Credit and repayment require customer.
    if transaction_type in {
        "udhaar",
        "udhaar_wapsi"
    }:
        if not entry["customer"]:
            missing.append("customer")

    return missing


def make_follow_up_question(missing):
    questions = {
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

    all_missing = []

    for entry in result["entries"]:
        missing = check_missing_information(entry)
        all_missing.extend(missing)

    all_missing = list(dict.fromkeys(all_missing))

    if all_missing:
        result["needs_follow_up"] = True
        result["follow_up_question"] = (
            make_follow_up_question(all_missing)
        )
        result["ready_for_confirmation"] = False

    else:
        result["needs_follow_up"] = False
        result["follow_up_question"] = None
        result["ready_for_confirmation"] = True

    return result


def confirm_entry(result, confirmed):
    if result.get("needs_follow_up"):
        return {
            "status": "incomplete",
            "message": "Please provide missing information."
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
