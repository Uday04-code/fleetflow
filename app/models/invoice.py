from sqlalchemy import CheckConstraint
from app.extensions import db


class Invoice(db.Model):
    """Represents a single invoice generated for one transportation entry."""

    __tablename__ = "invoices"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="chk_invoices_total"),
    )

    invoice_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    entry_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "transport_entries.entry_id", ondelete="RESTRICT", onupdate="CASCADE"
        ),
        nullable=False,
        unique=True,
    )
    invoice_number = db.Column(db.String(50), nullable=False, unique=True)
    invoice_date = db.Column(db.Date, nullable=False)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)

    transport_entry = db.relationship("TransportEntry", back_populates="invoice")

    def to_dict(self) -> dict:
        entry = self.transport_entry
        party = entry.party if entry else None
        vehicle = entry.vehicle if entry else None
        return {
            "invoice_id": self.invoice_id,
            "entry_id": self.entry_id,
            "invoice_number": self.invoice_number,
            "invoice_date": (
                self.invoice_date.isoformat() if self.invoice_date else None
            ),
            "total_amount": float(self.total_amount) if self.total_amount is not None else 0.0,
            "transport_date": (
                entry.transport_date.isoformat() if entry and entry.transport_date else None
            ),
            "dc_number": entry.dc_number if entry else "",
            "loading": entry.loading if entry else "",
            "unloading": entry.unloading if entry else "",
            "quantity": float(entry.quantity) if entry and entry.quantity is not None else 0.0,
            "rate": float(entry.rate) if entry and entry.rate is not None else 0.0,
            "party_id": party.party_id if party else None,
            "party_name": party.party_name if party else "",
            "party_address": party.address if party else "",
            "party_gstin": party.gstin if party else "",
            "vehicle_id": vehicle.vehicle_id if vehicle else None,
            "vehicle_number": vehicle.vehicle_number if vehicle else "",
            "vehicle_type": vehicle.vehicle_type if vehicle else "",
        }
