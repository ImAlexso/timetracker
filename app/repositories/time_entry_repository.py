from app.extensions import db
from app.models import TimeEntry


def get_time_entry(entry_id):
    return db.session.get(TimeEntry, entry_id)


def list_time_entries():
    return (
        TimeEntry.query
        .order_by(TimeEntry.entry_date.desc(), TimeEntry.start_time.asc())
        .all()
    )


def list_time_entries_on_date(entry_date):
    return (
        TimeEntry.query
        .filter(TimeEntry.entry_date == entry_date)
        .order_by(TimeEntry.start_time.asc())
        .all()
    )


def list_time_entries_between(start_date, end_date):
    return (
        TimeEntry.query
        .filter(TimeEntry.entry_date >= start_date)
        .filter(TimeEntry.entry_date < end_date)
        .order_by(TimeEntry.entry_date.asc(), TimeEntry.start_time.asc())
        .all()
    )


def search_time_entries(filters=None):
    filters = filters or {}
    query = TimeEntry.query

    start_date = filters.get("start_date")
    end_date = filters.get("end_date")

    if start_date:
        query = query.filter(TimeEntry.entry_date >= start_date)

    if end_date:
        query = query.filter(TimeEntry.entry_date <= end_date)

    if filters.get("activity_type"):
        query = query.filter(TimeEntry.activity_type == filters["activity_type"])

    if filters.get("project_id"):
        query = query.filter(TimeEntry.project_id == filters["project_id"])

    if filters.get("category_id"):
        query = query.filter(TimeEntry.category_id == filters["category_id"])

    if filters.get("subcategory_id"):
        query = query.filter(TimeEntry.subcategory_id == filters["subcategory_id"])

    if filters.get("driver_id"):
        query = query.filter(TimeEntry.driver_id == filters["driver_id"])

    if filters.get("request_id"):
        query = query.filter(TimeEntry.request_id.ilike(f"%{filters['request_id']}%"))

    return (
        query
        .order_by(TimeEntry.entry_date.desc(), TimeEntry.start_time.asc())
        .all()
    )


def find_overlapping_entries(entry_date, start_time, end_time, ignore_entry_id=None):
    query = TimeEntry.query.filter(
        TimeEntry.entry_date == entry_date,
        TimeEntry.start_time < end_time,
        TimeEntry.end_time > start_time,
    )

    if ignore_entry_id is not None:
        query = query.filter(TimeEntry.id != ignore_entry_id)

    return query.all()


def save_time_entry(time_entry):
    db.session.add(time_entry)
    db.session.commit()
    return time_entry


def delete_time_entry(time_entry):
    db.session.delete(time_entry)
    db.session.commit()
