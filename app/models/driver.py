from datetime import datetime

from app.extensions import db


class Driver(db.Model):
    __tablename__ = "drivers"

    id = db.Column(db.Integer, primary_key=True)
    subcategory_id = db.Column(
        db.Integer,
        db.ForeignKey("cost_subcategories.id"),
        nullable=False,
    )

    name = db.Column(db.String(150), nullable=False)
    tag = db.Column(db.String(50), nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    subcategory = db.relationship("CostSubcategory", back_populates="drivers")
    time_entries = db.relationship("TimeEntry", back_populates="driver")

    __table_args__ = (
        db.UniqueConstraint("subcategory_id", "tag", name="uq_driver_subcategory_tag"),
    )

    def __repr__(self):
        return f"<Driver {self.tag} - {self.name}>"
