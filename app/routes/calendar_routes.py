from datetime import datetime, timedelta

from flask import Blueprint, jsonify, render_template, request, url_for

from app.repositories.time_entry_repository import list_time_entries_between


calendar_bp = Blueprint("calendar", __name__, url_prefix="/calendar")


@calendar_bp.get("")
def calendar_index():
    return render_template("calendar/index.html")


@calendar_bp.get("/events")
def calendar_events():
    start_param = request.args.get("start")
    end_param = request.args.get("end")

    if start_param:
        start_date = datetime.fromisoformat(start_param.replace("Z", "+00:00")).date()
    else:
        start_date = datetime.today().date() - timedelta(days=31)

    if end_param:
        end_date = datetime.fromisoformat(end_param.replace("Z", "+00:00")).date()
    else:
        end_date = datetime.today().date() + timedelta(days=31)

    entries = list_time_entries_between(start_date, end_date)

    events = []

    for entry in entries:
        start_dt = datetime.combine(entry.entry_date, entry.start_time)
        end_dt = datetime.combine(entry.entry_date, entry.end_time)

        request_part = ""
        if entry.request_id:
            request_part = f"{entry.request_id} - "
        elif entry.request_title:
            request_part = f"{entry.request_title} - "

        title = (
            f"{request_part}"
            f"{entry.project.code} / {entry.driver.tag} "
            f"({entry.duration_blocks} bloque{'s' if entry.duration_blocks != 1 else ''})"
        )

        events.append({
            "id": entry.id,
            "title": title,
            "start": start_dt.isoformat(),
            "end": end_dt.isoformat(),
            "url": url_for("entries.edit_entry_form", entry_id=entry.id),
            "extendedProps": {
                "description": entry.description,
                "project": f"{entry.project.code} - {entry.project.name}",
                "category": entry.category.name,
                "subcategory": entry.subcategory.name,
                "driver": f"{entry.driver.tag} - {entry.driver.name}",
                "request_id": entry.request_id,
                "request_title": entry.request_title,
                "duration_minutes": entry.duration_minutes,
                "duration_blocks": entry.duration_blocks,
            },
        })

    return jsonify(events)
