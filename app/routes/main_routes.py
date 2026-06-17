from datetime import date, datetime

from flask import Blueprint, render_template, request

from app.services.time_entry_service import QUICK_TEMPLATES, build_daily_summary


main_bp = Blueprint("main", __name__)


def _parse_date(value):
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


@main_bp.get("/")
@main_bp.get("/today")
def index():
    selected_date = _parse_date(request.args.get("date")) or date.today()
    summary = build_daily_summary(selected_date)

    return render_template(
        "index.html",
        summary=summary,
        quick_templates=QUICK_TEMPLATES,
    )
