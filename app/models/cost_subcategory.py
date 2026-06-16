from datetime import datetime

from app.extensions import db


class CostSubcategory(db.Model):
    __tablename__ = "cost_subcategories"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer,
        db.ForeignKey("cost_categories.id"),
        nullable=False,
    )

    name = db.Column(db.String(150), nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    category = db.relationship("CostCategory", back_populates="subcategories")
    drivers = db.relationship("Driver", back_populates="subcategory")
    time_entries = db.relationship("TimeEntry", back_populates="subcategory")

    __table_args__ = (
        db.UniqueConstraint("category_id", "name", name="uq_subcategory_category_name"),
    )

    def __repr__(self):
        return f"<CostSubcategory {self.name}>"
