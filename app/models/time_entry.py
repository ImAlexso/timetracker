from datetime import datetime

from app.extensions import db


class TimeEntry(db.Model):
    __tablename__ = "time_entries"

    id = db.Column(db.Integer, primary_key=True)

    activity_type = db.Column(db.String(80), nullable=False)
    request_id = db.Column(db.String(50), nullable=True)
    request_title = db.Column(db.String(250), nullable=True)

    entry_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    duration_minutes = db.Column(db.Integer, nullable=False)
    duration_blocks = db.Column(db.Integer, nullable=False)

    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("cost_categories.id"), nullable=False)
    subcategory_id = db.Column(
        db.Integer,
        db.ForeignKey("cost_subcategories.id"),
        nullable=False,
    )
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"), nullable=False)

    description = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship("Project", back_populates="time_entries")
    category = db.relationship("CostCategory", back_populates="time_entries")
    subcategory = db.relationship("CostSubcategory", back_populates="time_entries")
    driver = db.relationship("Driver", back_populates="time_entries")

    def __repr__(self):
        return f"<TimeEntry {self.entry_date} {self.start_time}-{self.end_time}>"
