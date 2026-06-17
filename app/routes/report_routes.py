from datetime import date, datetime, timedelta

from flask import Blueprint, render_template, request

from app.repositories.catalog_repository import (
    list_active_categories,
    list_active_drivers,
    list_active_projects,
    list_active_subcategories,
)
from app.services.report_service import get_report_summary
from app.services.time_entry_service import ALLOWED_ACTIVITY_TYPES


report_bp = Blueprint("reports", __name__, url_prefix="/reports")


def _parse_date(value):
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _parse_int(value):
    if value in (None, ""):
        return None

    try:
        return int(value)
    except ValueError:
        return None


def _month_start(value):
    return value.replace(day=1)


def _next_month_start(value):
    if value.month == 12:
        return value.replace(year=value.year + 1, month=1, day=1)

    return value.replace(month=value.month + 1, day=1)


def _resolve_date_range(args):
    today = date.today()
    preset = args.get("preset") or "this_month"

    if preset == "today":
        return preset, today, today

    if preset == "this_week":
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=6)
        return preset, start_date, end_date

    if preset == "last_month":
        this_month = _month_start(today)
        previous_month_end = this_month - timedelta(days=1)
        previous_month_start = _month_start(previous_month_end)
        return preset, previous_month_start, previous_month_end

    if preset == "custom":
        return preset, _parse_date(args.get("start_date")), _parse_date(args.get("end_date"))

    start_date = _month_start(today)
    end_date = _next_month_start(today) - timedelta(days=1)
    return "this_month", start_date, end_date


@report_bp.get("")
def reports_index():
    preset, start_date, end_date = _resolve_date_range(request.args)

    filters = {
        "start_date": start_date,
        "end_date": end_date,
        "activity_type": request.args.get("activity_type") or None,
        "project_id": _parse_int(request.args.get("project_id")),
        "category_id": _parse_int(request.args.get("category_id")),
        "subcategory_id": _parse_int(request.args.get("subcategory_id")),
        "driver_id": _parse_int(request.args.get("driver_id")),
        "request_id": (request.args.get("request_id") or "").strip() or None,
    }

    summary = get_report_summary(filters)

    selected_filters = {
        "preset": preset,
        "start_date": start_date.isoformat() if start_date else "",
        "end_date": end_date.isoformat() if end_date else "",
        "activity_type": request.args.get("activity_type") or "",
        "project_id": request.args.get("project_id") or "",
        "category_id": request.args.get("category_id") or "",
        "subcategory_id": request.args.get("subcategory_id") or "",
        "driver_id": request.args.get("driver_id") or "",
        "request_id": request.args.get("request_id") or "",
    }

    return render_template(
        "reports/index.html",
        summary=summary,
        filters=selected_filters,
        activity_types=ALLOWED_ACTIVITY_TYPES,
        projects=list_active_projects(),
        categories=list_active_categories(),
        subcategories=list_active_subcategories(),
        drivers=list_active_drivers(),
    )
