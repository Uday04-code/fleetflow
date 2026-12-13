from datetime import date
from app.extensions import db
from app.models.invoice import Invoice
from app.models.transport import TransportEntry
from app.utils.validators import ValidationError


def generate_invoice_number(invoice_date: date, entry_id: int) -> str:
    """Generate a unique invoice number in INV-YYYY-XXXX format."""
    base = f"INV-{invoice_date.year}-{entry_id:04d}"
    if not Invoice.query.filter_by(invoice_number=base).first():
        return base
    suffix = 1
    while True:
        candidate = f"{base}-{suffix}"
        if not Invoice.query.filter_by(invoice_number=candidate).first():
            return candidate
        suffix += 1


def create_or_get_invoice(
    entry_id: int, invoice_date: date | None = None
) -> tuple[Invoice, bool]:
    """
    Create an invoice for a transport entry inside a transaction, or return
    the existing invoice if one has already been generated for that entry.

    Returns:
        (invoice, created_flag)
    """
    entry = db.session.get(TransportEntry, entry_id)
    if not entry:
        raise ValidationError(
            f"Transport entry with ID {entry_id} was not found.", status_code=404
        )

    existing = Invoice.query.filter_by(entry_id=entry_id).first()
    if existing:
        return existing, False

    inv_date = invoice_date or date.today()
    inv_number = generate_invoice_number(inv_date, entry_id)
    total_amount = entry.computed_amount

    invoice = Invoice(
        entry_id=entry_id,
        invoice_number=inv_number,
        invoice_date=inv_date,
        total_amount=total_amount,
    )
    db.session.add(invoice)
    db.session.commit()
    return invoice, True
