from datetime import date, datetime
from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    """Raised when client input fails server-side validation."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def require_non_empty_str(
    data: dict, field: str, label: str, max_len: int | None = None
) -> str:
    value = data.get(field)
    if value is None or not str(value).strip():
        raise ValidationError(f"{label} is required.")
    cleaned = str(value).strip()
    if max_len and len(cleaned) > max_len:
        raise ValidationError(f"{label} must not exceed {max_len} characters.")
    return cleaned


def optional_str(
    data: dict, field: str, max_len: int | None = None
) -> str | None:
    value = data.get(field)
    if value is None:
        return None
    cleaned = str(value).strip()
    if not cleaned:
        return None
    if max_len and len(cleaned) > max_len:
        raise ValidationError(f"{field} must not exceed {max_len} characters.")
    return cleaned


def parse_positive_int(data: dict, field: str, label: str) -> int:
    value = data.get(field)
    if value is None or str(value).strip() == "":
        raise ValidationError(f"{label} is required.")
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a valid integer.")
    if parsed <= 0:
        raise ValidationError(f"{label} must be a positive integer.")
    return parsed


def parse_non_negative_decimal(data: dict, field: str, label: str) -> Decimal:
    value = data.get(field)
    if value is None or str(value).strip() == "":
        raise ValidationError(f"{label} is required.")
    try:
        parsed = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{label} must be a valid number.")
    if parsed < 0:
        raise ValidationError(f"{label} cannot be negative.")
    return parsed.quantize(Decimal("0.01"))


def parse_date(data: dict, field: str, label: str) -> date:
    value = data.get(field)
    if value is None or str(value).strip() == "":
        raise ValidationError(f"{label} is required.")
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{label} must be in YYYY-MM-DD format.")


def calculate_amount(quantity: Decimal, rate: Decimal) -> Decimal:
    """Calculate transportation amount = quantity * rate rounded to 2 decimal places."""
    if quantity < 0 or rate < 0:
        raise ValidationError("Quantity and rate cannot be negative.")
    return (quantity * rate).quantize(Decimal("0.01"))
