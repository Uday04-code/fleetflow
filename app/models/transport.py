from decimal import Decimal
from sqlalchemy import CheckConstraint, Computed
from app.extensions import db


class TransportEntry(db.Model):
    """Represents an individual transportation load."""

    __tablename__ = "transport_entries"
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="chk_transport_quantity"),
        CheckConstraint("rate >= 0", name="chk_transport_rate"),
    )

    entry_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    party_id = db.Column(
        db.Integer,
        db.ForeignKey("parties.party_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.vehicle_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    transport_date = db.Column(db.Date, nullable=False)
    dc_number = db.Column(db.String(50), nullable=True)
    loading = db.Column(db.String(150), nullable=False)
    unloading = db.Column(db.String(150), nullable=False)
    quantity = db.Column(db.Numeric(12, 2), nullable=False)
    rate = db.Column(db.Numeric(12, 2), nullable=False)
    amount = db.Column(
        db.Numeric(12, 2),
        Computed("quantity * rate", persisted=True),
        nullable=True,
    )

    party = db.relationship("Party", back_populates="transport_entries")
    vehicle = db.relationship("Vehicle", back_populates="transport_entries")
    invoice = db.relationship(
        "Invoice",
        back_populates="transport_entry",
        uselist=False,
        passive_deletes=True,
    )

    @property
    def computed_amount(self) -> Decimal:
        """Return persisted DB amount if available, otherwise calculate quantity * rate."""
        if self.amount is not None:
            return Decimal(str(self.amount))
        qty = Decimal(str(self.quantity or 0))
        rt = Decimal(str(self.rate or 0))
        return (qty * rt).quantize(Decimal("0.01"))

    def to_dict(self) -> dict:
        return {
            "entry_id": self.entry_id,
            "party_id": self.party_id,
            "party_name": self.party.party_name if self.party else None,
            "vehicle_id": self.vehicle_id,
            "vehicle_number": self.vehicle.vehicle_number if self.vehicle else None,
            "vehicle_type": self.vehicle.vehicle_type if self.vehicle else None,
            "transport_date": (
                self.transport_date.isoformat() if self.transport_date else None
            ),
            "dc_number": self.dc_number or "",
            "loading": self.loading,
            "unloading": self.unloading,
            "quantity": float(self.quantity) if self.quantity is not None else 0.0,
            "rate": float(self.rate) if self.rate is not None else 0.0,
            "amount": float(self.computed_amount),
            "invoice_id": self.invoice.invoice_id if self.invoice else None,
            "invoice_number": self.invoice.invoice_number if self.invoice else None,
        }
