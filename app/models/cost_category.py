from datetime import datetime

from app.extensions import db


class CostCategory(db.Model):
    __tablename__ = "cost_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False, unique=True)
    active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    subcategories = db.relationship("CostSubcategory", back_populates="category")
    time_entries = db.relationship("TimeEntry", back_populates="category")

    def __repr__(self):
        return f"<CostCategory {self.name}>"
