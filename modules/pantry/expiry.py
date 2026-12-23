from datetime import date, timedelta


def get_expiry_status(expiry_date):
    expiry = date.fromisoformat(expiry_date)
    today = date.today()

    if expiry < today:
        return "Expired"

    elif expiry <= today + timedelta(days=3):
        return "Expiring Soon"

    else:
        return "Within Date"