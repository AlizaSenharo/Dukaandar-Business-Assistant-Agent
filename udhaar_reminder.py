def generate_reminder(
    customer,
    amount,
    days_overdue,
    tone=None
):
    if not customer or not customer.strip():
        raise ValueError("Customer name is required.")

    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError("Amount must be a number.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if isinstance(days_overdue, bool) or not isinstance(days_overdue, int):
        raise ValueError("Days overdue must be a whole number.")

    if days_overdue < 0:
        raise ValueError("Days overdue cannot be negative.")

    name = customer.strip()

    if tone == "friendly" or days_overdue <= 7:
        return (
            f"Assalam-o-Alaikum {name}! "
            f"Aap ke Rs. {amount:,.0f} baqi hain. "
            "Jab aasani ho, please payment kar dein. Shukriya!"
        )

    if tone == "formal" or days_overdue >= 21:
        return (
            f"Assalam-o-Alaikum {name}, "
            f"hamare record ke mutabiq Rs. {amount:,.0f} "
            "ki payment abhi pending hai. "
            "Barah-e-karam payment ya expected date confirm kar dein."
        )

    return (
        f"Assalam-o-Alaikum {name}, "
        f"aap ke Rs. {amount:,.0f} baqi hain. "
        "Meherbani farma kar payment ka update de dein. Shukriya."
    )
