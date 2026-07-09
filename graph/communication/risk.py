def build_communication_plan(recommendation_category: str) -> dict:
    """Determine which communication channels to use based on recommendation category."""
    if recommendation_category == "REJECT":
        channels = ["email", "sms"]
        send_email = True
        send_sms = True
    elif recommendation_category == "MANUAL_REVIEW":
        channels = ["email"]
        send_email = True
        send_sms = False
    elif recommendation_category == "CONDITIONAL_APPROVE":
        channels = ["email", "sms"]
        send_email = True
        send_sms = True
    else:
        channels = ["sms", "email"]
        send_email = True
        send_sms = True

    return {
        "channels": channels,
        "send_email": send_email,
        "send_sms": send_sms,
    }
