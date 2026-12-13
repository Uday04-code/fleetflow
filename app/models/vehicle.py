from app.extensions import db


class Vehicle(db.Model):
    """Represents a commercial transport vehicle in the fleet."""

    __tablename__ = "vehicles"

    vehicle_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    vehicle_number = db.Column(db.String(20), nullable=False, unique=True)
    vehicle_type = db.Column(db.String(50), nullable=True)

    transport_entries = db.relationship(
        "TransportEntry",
        back_populates="vehicle",
        passive_deletes=True,
        lazy="select",
    )

    def to_dict(self, include_stats: bool = False) -> dict:
        data = {
            "vehicle_id": self.vehicle_id,
            "vehicle_number": self.vehicle_number,
            "vehicle_type": self.vehicle_type or "",
        }
        if include_stats:
            entries = self.transport_entries or []
            data["total_trips"] = len(entries)
            data["total_revenue"] = float(
                sum((e.computed_amount for e in entries), 0)
            )
        return data
