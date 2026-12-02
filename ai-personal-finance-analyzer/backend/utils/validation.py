from datetime import date
from decimal import Decimal, InvalidOperation
import re


def error(message, status=400):
    return {"error": message}, status


def positive_amount(value, field="amount"):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{field} must be a valid number")
    if not amount.is_finite() or amount <= 0 or amount > Decimal("9999999999.99"):
        raise ValueError(f"{field} must be greater than zero")
    return amount.quantize(Decimal("0.01"))


def parse_date(value, field="date", required=True):
    if not value:
        if required:
            raise ValueError(f"{field} is required")
        return None
    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        raise ValueError(f"{field} must use YYYY-MM-DD format")


def validate_email(email):
    return isinstance(email, str) and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()) is not None


def required_text(value, field, max_length=255):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    value = value.strip()
    if len(value) > max_length:
        raise ValueError(f"{field} must be at most {max_length} characters")
    return value
