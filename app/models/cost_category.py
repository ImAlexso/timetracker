from datetime import datetime

from app.extensions import db


class CostCategory(db.Model):
    __tablename__ = "cost_categories"

    id = db.Column(db.Integer, primary_key=True)

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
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

    project = db.relationship("Project", back_populates="cost_categories")
    subcategories = db.relationship("CostSubcategory", back_populates="category")
    time_entries = db.relationship("TimeEntry", back_populates="category")

    __table_args__ = (
        db.UniqueConstraint("project_id", "name", name="uq_category_project_name"),
    )

    def __repr__(self):
        return f"<CostCategory {self.name}>"
