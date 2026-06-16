from datetime import datetime

from flask import Blueprint, send_file

from app.exports.excel_exporter import build_time_entries_excel


export_bp = Blueprint("exports", __name__, url_prefix="/exports")


@export_bp.get("/excel")
def export_excel():
    output = build_time_entries_excel()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"timetracker_imputaciones_{timestamp}.xlsx"

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
