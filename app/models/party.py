from app.extensions import db


class Party(db.Model):
    """Represents a client or company that books transportation."""

    __tablename__ = "parties"

    party_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    party_name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.Text, nullable=True)
    gstin = db.Column(db.String(20), unique=True, nullable=True)

    transport_entries = db.relationship(
        "TransportEntry",
        back_populates="party",
        passive_deletes=True,
        lazy="select",
    )

    def to_dict(self, include_stats: bool = False) -> dict:
        data = {
            "party_id": self.party_id,
            "party_name": self.party_name,
            "address": self.address or "",
            "gstin": self.gstin or "",
        }
        if include_stats:
            entries = self.transport_entries or []
            data["total_loads"] = len(entries)
            data["total_amount"] = float(
                sum((e.computed_amount for e in entries), 0)
            )
        return data
