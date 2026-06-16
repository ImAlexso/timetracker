from datetime import datetime

from app.extensions import db


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), nullable=False, unique=True)
    name = db.Column(db.String(150), nullable=False)
    project_type = db.Column(db.Enum("internal", "finalista"), nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    cost_categories = db.relationship("CostCategory", back_populates="project")
    time_entries = db.relationship("TimeEntry", back_populates="project")

    def __repr__(self):
        return f"<Project {self.code} - {self.name}>"
