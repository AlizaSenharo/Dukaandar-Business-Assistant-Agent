def generate_reminder(
    customer_name,
    amount,
    tone="polite"
):
    if not customer_name:
        raise ValueError("Customer name is required.")

    if amount is None or amount <= 0:
        raise ValueError("Enter a valid outstanding amount.")

    if tone == "friendly":
        message = (
            f"Assalam o Alaikum {customer_name}! "
            f"Aap ke Rs. {amount} baqi hain. "
            "Jab aasani ho payment kar dein. Shukriya!"
        )

    elif tone == "formal":
        message = (
            f"Assalam o Alaikum {customer_name}, "
            f"hamare record ke mutabiq aap ke Rs. "
            f"{amount} baqi hain. Barah-e-karam "
            "payment kar dein. Shukriya."
        )

    else:
        message = (
            f"Assalam o Alaikum {customer_name}! "
            f"Ye aap ke Rs. {amount} ke baqi udhaar "
            "ki ek polite reminder hai. Jab mumkin "
            "ho payment kar dein. Bohat shukriya!"
        )

    return message
