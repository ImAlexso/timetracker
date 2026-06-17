from datetime import datetime

from app.models import TimeEntry
from app.repositories.catalog_repository import (
    get_project,
    get_category,
    get_subcategory,
    get_driver,
)
from app.repositories.time_entry_repository import (
    get_time_entry,
    list_time_entries_on_date,
    find_overlapping_entries,
    save_time_entry,
    delete_time_entry,
)
from app.services.exceptions import BusinessRuleError


ALLOWED_ACTIVITY_TYPES = {
    "project_development": "Desarrollo del Proyecto/Producto",
    "internal_meeting": "Reuniones internas",
    "other": "Otra actividad",
}


QUICK_TEMPLATES = {
    "daily": {
        "label": "Daily",
        "activity_type": "internal_meeting",
        "project_code": "5925",
        "subcategory_name": "Dailys",
        "driver_tag": "GEST",
        "request_title": "Daily",
        "description": "Daily / seguimiento del equipo.",
    },
    "internal_meeting": {
        "label": "Reunión interna",
        "activity_type": "internal_meeting",
        "project_code": "5925",
        "subcategory_name": "Seguimiento Equipo",
        "driver_tag": "GEST",
        "request_title": "Reunión interna",
        "description": "Reunión interna / seguimiento de tareas.",
    },
    "outage": {
        "label": "Corte / indisponibilidad",
        "activity_type": "other",
        "project_code": "5925",
        "subcategory_name": "Servicios Generales",
        "driver_tag": "SGEN",
        "request_title": "Corte / indisponibilidad",
        "description": "Corte, indisponibilidad o tarea de servicios generales.",
    },
    "training": {
        "label": "Formación",
        "activity_type": "other",
        "project_code": "5925",
        "subcategory_name": "Formación",
        "driver_tag": "FORM",
        "request_title": "Formación",
        "description": "Formación / estudio técnico.",
    },
    "user_support": {
        "label": "Soporte usuario",
        "activity_type": "other",
        "project_code": "6269",
        "subcategory_name": "Soporte Usuario",
        "driver_tag": "USSUP",
        "request_title": "Soporte usuario",
        "description": "Soporte a usuario.",
    },
    "acronis": {
        "label": "Acronis",
        "activity_type": "other",
        "project_code": "5919",
        "subcategory_name": "Acronis",
        "driver_tag": "ACRON",
        "request_title": "Acronis",
        "description": "Tarea relacionada con Acronis.",
    },
    "vpn": {
        "label": "VPN / Fortigate",
        "activity_type": "other",
        "project_code": "5921",
        "subcategory_name": "Azure VPN Gateway",
        "driver_tag": "AZVPN",
        "request_title": "VPN / Fortigate",
        "description": "Tarea relacionada con VPN, acceso remoto o Fortigate.",
    },
    "azure_devops": {
        "label": "Azure DevOps",
        "activity_type": "project_development",
        "project_code": "5920",
        "subcategory_name": "Azure DevOps",
        "driver_tag": "AZDEV",
        "request_title": "Azure DevOps",
        "description": "Tarea relacionada con Azure DevOps.",
    },
    "bastion": {
        "label": "Bastion",
        "activity_type": "other",
        "project_code": "5921",
        "subcategory_name": "Azure Bastion Host",
        "driver_tag": "AZBH",
        "request_title": "Bastion",
        "description": "Tarea relacionada con Azure Bastion.",
    },
    "smax": {
        "label": "SMAX",
        "activity_type": "other",
        "project_code": "6270",
        "subcategory_name": "SMAX",
        "driver_tag": "SMAX",
        "request_title": "SMAX",
        "description": "Tarea relacionada con SMAX.",
    },
    "m365": {
        "label": "M365 / Teams / SharePoint",
        "activity_type": "other",
        "project_code": "6269",
        "subcategory_name": "Microsoft 365, SharePoint, Teams",
        "driver_tag": "M365",
        "request_title": "M365 / Teams / SharePoint",
        "description": "Tarea relacionada con Microsoft 365, Teams o SharePoint.",
    },
}


def format_minutes(minutes):
    hours = minutes // 60
    rest = minutes % 60

    if hours == 0:
        return f"{minutes} min"

    if rest == 0:
        return f"{hours}h"

    return f"{hours}h {rest}min"


def is_half_hour_time(value):
    return (
        value.minute in (0, 30)
        and value.second == 0
        and value.microsecond == 0
    )


def calculate_duration_minutes(entry_date, start_time, end_time):
    start_dt = datetime.combine(entry_date, start_time)
    end_dt = datetime.combine(entry_date, end_time)

    return int((end_dt - start_dt).total_seconds() // 60)


def calculate_duration_blocks(duration_minutes):
    return duration_minutes // 30


def detect_gaps(entries):
    ordered_entries = sorted(entries, key=lambda entry: entry.start_time)
    gaps = []
    previous_end = None

    for entry in ordered_entries:
        if previous_end is not None and previous_end < entry.start_time:
            start_dt = datetime.combine(entry.entry_date, previous_end)
            end_dt = datetime.combine(entry.entry_date, entry.start_time)
            minutes = int((end_dt - start_dt).total_seconds() // 60)

            gaps.append({
                "start_time": previous_end,
                "end_time": entry.start_time,
                "duration_minutes": minutes,
                "duration_label": format_minutes(minutes),
            })

        if previous_end is None or entry.end_time > previous_end:
            previous_end = entry.end_time

    return gaps


def build_daily_summary(entry_date):
    entries = list_time_entries_on_date(entry_date)

    total_minutes = sum(entry.duration_minutes for entry in entries)
    total_blocks = sum(entry.duration_blocks for entry in entries)
    target_minutes = 8 * 60
    pending_minutes = max(target_minutes - total_minutes, 0)
    excess_minutes = max(total_minutes - target_minutes, 0)

    if total_minutes == 0:
        status = "sin_imputar"
        status_label = "Sin imputar"
        status_class = "secondary"
    elif total_minutes < target_minutes:
        status = "parcial"
        status_label = "Parcial"
        status_class = "warning"
    elif total_minutes == target_minutes:
        status = "completo"
        status_label = "Completo"
        status_class = "success"
    else:
        status = "exceso"
        status_label = "Exceso"
        status_class = "danger"

    return {
        "entry_date": entry_date,
        "entries": entries,
        "gaps": detect_gaps(entries),
        "total_minutes": total_minutes,
        "total_blocks": total_blocks,
        "total_label": format_minutes(total_minutes),
        "target_minutes": target_minutes,
        "target_label": format_minutes(target_minutes),
        "pending_minutes": pending_minutes,
        "pending_label": format_minutes(pending_minutes),
        "excess_minutes": excess_minutes,
        "excess_label": format_minutes(excess_minutes),
        "status": status,
        "status_label": status_label,
        "status_class": status_class,
    }


def validate_time_entry_data(data, ignore_entry_id=None):
    errors = []

    activity_type = (data.get("activity_type") or "").strip()
    request_id = (data.get("request_id") or "").strip() or None
    request_title = (data.get("request_title") or "").strip() or None

    entry_date = data.get("entry_date")
    start_time = data.get("start_time")
    end_time = data.get("end_time")

    project_id = data.get("project_id")
    category_id = data.get("category_id")
    subcategory_id = data.get("subcategory_id")
    driver_id = data.get("driver_id")

    description = (data.get("description") or "").strip()

    if not activity_type:
        errors.append("El tipo de actividad es obligatorio.")
    elif activity_type not in ALLOWED_ACTIVITY_TYPES:
        errors.append("El tipo de actividad seleccionado no es válido.")

    if not entry_date:
        errors.append("La fecha es obligatoria.")

    if not start_time:
        errors.append("La hora de inicio es obligatoria.")

    if not end_time:
        errors.append("La hora de fin es obligatoria.")

    if not description:
        errors.append("La descripción es obligatoria.")

    if errors:
        raise BusinessRuleError(errors)

    if not is_half_hour_time(start_time):
        errors.append("La hora de inicio debe estar en saltos de 30 minutos.")

    if not is_half_hour_time(end_time):
        errors.append("La hora de fin debe estar en saltos de 30 minutos.")

    if start_time >= end_time:
        errors.append("La hora de inicio debe ser menor que la hora de fin.")

    duration_minutes = calculate_duration_minutes(entry_date, start_time, end_time)

    if duration_minutes <= 0:
        errors.append("La duración debe ser mayor que cero.")

    if duration_minutes % 30 != 0:
        errors.append("La duración debe ser múltiplo de 30 minutos.")

    project = get_project(project_id)
    category = get_category(category_id)
    subcategory = get_subcategory(subcategory_id)
    driver = get_driver(driver_id)

    if not project:
        errors.append("El proyecto seleccionado no existe.")
    elif not project.active:
        errors.append("El proyecto seleccionado está inactivo.")

    if not category:
        errors.append("La categoría seleccionada no existe.")
    elif not category.active:
        errors.append("La categoría seleccionada está inactiva.")

    if not subcategory:
        errors.append("La subcategoría seleccionada no existe.")
    elif not subcategory.active:
        errors.append("La subcategoría seleccionada está inactiva.")

    if not driver:
        errors.append("El driver seleccionado no existe.")
    elif not driver.active:
        errors.append("El driver seleccionado está inactivo.")

    if project and category and category.project_id != project.id:
        errors.append("La categoría seleccionada no pertenece al proyecto indicado.")

    if category and subcategory and subcategory.category_id != category.id:
        errors.append("La subcategoría seleccionada no pertenece a la categoría indicada.")

    if subcategory and driver and driver.subcategory_id != subcategory.id:
        errors.append("El driver seleccionado no pertenece a la subcategoría indicada.")

    overlaps = find_overlapping_entries(
        entry_date=entry_date,
        start_time=start_time,
        end_time=end_time,
        ignore_entry_id=ignore_entry_id,
    )

    if overlaps:
        errors.append("Ya existe una imputación que se solapa con ese horario.")

    if errors:
        raise BusinessRuleError(errors)

    return {
        "activity_type": activity_type,
        "request_id": request_id,
        "request_title": request_title,
        "duration_minutes": duration_minutes,
        "duration_blocks": calculate_duration_blocks(duration_minutes),
        "description": description,
    }


def create_time_entry(data):
    calculated = validate_time_entry_data(data)

    time_entry = TimeEntry(
        activity_type=calculated["activity_type"],
        request_id=calculated["request_id"],
        request_title=calculated["request_title"],
        entry_date=data["entry_date"],
        start_time=data["start_time"],
        end_time=data["end_time"],
        duration_minutes=calculated["duration_minutes"],
        duration_blocks=calculated["duration_blocks"],
        project_id=data["project_id"],
        category_id=data["category_id"],
        subcategory_id=data["subcategory_id"],
        driver_id=data["driver_id"],
        description=calculated["description"],
    )

    return save_time_entry(time_entry)


def update_time_entry(entry_id, data):
    time_entry = get_time_entry(entry_id)

    if not time_entry:
        raise BusinessRuleError("La imputación indicada no existe.")

    calculated = validate_time_entry_data(data, ignore_entry_id=entry_id)

    time_entry.activity_type = calculated["activity_type"]
    time_entry.request_id = calculated["request_id"]
    time_entry.request_title = calculated["request_title"]
    time_entry.entry_date = data["entry_date"]
    time_entry.start_time = data["start_time"]
    time_entry.end_time = data["end_time"]
    time_entry.duration_minutes = calculated["duration_minutes"]
    time_entry.duration_blocks = calculated["duration_blocks"]
    time_entry.project_id = data["project_id"]
    time_entry.category_id = data["category_id"]
    time_entry.subcategory_id = data["subcategory_id"]
    time_entry.driver_id = data["driver_id"]
    time_entry.description = calculated["description"]

    return save_time_entry(time_entry)


def delete_entry(entry_id):
    time_entry = get_time_entry(entry_id)

    if not time_entry:
        raise BusinessRuleError("La imputación indicada no existe.")

    delete_time_entry(time_entry)
