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
