from flask import Blueprint, render_template

from app.services.report_service import get_report_summary


report_bp = Blueprint("reports", __name__, url_prefix="/reports")


@report_bp.get("")
def reports_index():
    summary = get_report_summary()

    return render_template(
        "reports/index.html",
        summary=summary,
    )
