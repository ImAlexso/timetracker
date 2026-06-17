from datetime import date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.repositories.catalog_repository import (
    list_active_categories,
    list_active_drivers,
    list_active_projects,
    list_active_subcategories,
)
from app.repositories.time_entry_repository import (
    get_time_entry,
    search_time_entries,
)
from app.services.exceptions import BusinessRuleError
from app.services.time_entry_service import (
    ALLOWED_ACTIVITY_TYPES,
    QUICK_TEMPLATES,
    create_time_entry,
    delete_entry,
    update_time_entry,
)


entry_bp = Blueprint("entries", __name__, url_prefix="/entries")


def _parse_int(value):
    if value in (None, ""):
        return None

    return int(value)


def _parse_optional_int(value):
    if value in (None, ""):
        return None

    try:
        return int(value)
    except ValueError:
        return None


def _parse_date(value):
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _parse_time_entry_form(form):
    return {
        "activity_type": form.get("activity_type"),
        "request_id": form.get("request_id"),
        "request_title": form.get("request_title"),
        "entry_date": datetime.strptime(form.get("entry_date"), "%Y-%m-%d").date()
        if form.get("entry_date")
        else None,
        "start_time": datetime.strptime(form.get("start_time"), "%H:%M").time()
        if form.get("start_time")
        else None,
        "end_time": datetime.strptime(form.get("end_time"), "%H:%M").time()
        if form.get("end_time")
        else None,
        "project_id": _parse_int(form.get("project_id")),
        "category_id": _parse_int(form.get("category_id")),
        "subcategory_id": _parse_int(form.get("subcategory_id")),
        "driver_id": _parse_int(form.get("driver_id")),
        "description": form.get("description"),
    }


def _catalog_context():
    return {
        "activity_types": ALLOWED_ACTIVITY_TYPES,
        "projects": list_active_projects(),
        "categories": list_active_categories(),
        "subcategories": list_active_subcategories(),
        "drivers": list_active_drivers(),
    }


def _redirect_to_calendar_day(entry_date):
    if entry_date:
        return redirect(
            url_for(
                "calendar.calendar_index",
                date=entry_date.isoformat(),
                view="timeGridDay",
            )
        )

    return redirect(url_for("calendar.calendar_index"))


def _selected_filters_from_request():
    return {
        "start_date": request.args.get("start_date") or "",
        "end_date": request.args.get("end_date") or "",
        "activity_type": request.args.get("activity_type") or "",
        "project_id": request.args.get("project_id") or "",
        "category_id": request.args.get("category_id") or "",
        "subcategory_id": request.args.get("subcategory_id") or "",
        "driver_id": request.args.get("driver_id") or "",
        "request_id": request.args.get("request_id") or "",
    }


def _query_filters_from_request():
    return {
        "start_date": _parse_date(request.args.get("start_date")),
        "end_date": _parse_date(request.args.get("end_date")),
        "activity_type": request.args.get("activity_type") or None,
        "project_id": _parse_optional_int(request.args.get("project_id")),
        "category_id": _parse_optional_int(request.args.get("category_id")),
        "subcategory_id": _parse_optional_int(request.args.get("subcategory_id")),
        "driver_id": _parse_optional_int(request.args.get("driver_id")),
        "request_id": (request.args.get("request_id") or "").strip() or None,
    }


def _find_template_driver(template):
    for driver in list_active_drivers():
        subcategory = driver.subcategory
        category = subcategory.category
        project = category.project

        if project.code != template["project_code"]:
            continue

        if subcategory.name != template["subcategory_name"]:
            continue

        if driver.tag != template["driver_tag"]:
            continue

        return driver

    return None


def _apply_quick_template(form_data, template_key):
    template = QUICK_TEMPLATES.get(template_key)

    if not template:
        return form_data

    form_data.setdefault("activity_type", template["activity_type"])
    form_data.setdefault("request_title", template["request_title"])
    form_data.setdefault("description", template["description"])

    driver = _find_template_driver(template)

    if driver:
        subcategory = driver.subcategory
        category = subcategory.category
        project = category.project

        form_data["project_id"] = str(project.id)
        form_data["category_id"] = str(category.id)
        form_data["subcategory_id"] = str(subcategory.id)
        form_data["driver_id"] = str(driver.id)

    return form_data


@entry_bp.get("")
def list_entries():
    entries = search_time_entries(_query_filters_from_request())

    return render_template(
        "entries/list.html",
        entries=entries,
        filters=_selected_filters_from_request(),
        **_catalog_context(),
    )


@entry_bp.get("/new")
def new_entry():
    form_data = {}

    for field in ("entry_date", "start_time", "end_time"):
        value = request.args.get(field)
        if value:
            form_data[field] = value

    template_key = request.args.get("template")

    if template_key:
        form_data = _apply_quick_template(form_data, template_key)

    return render_template(
        "entries/form.html",
        entry=None,
        form_data=form_data,
        errors=[],
        **_catalog_context(),
    )


@entry_bp.get("/<int:entry_id>/duplicate")
def duplicate_entry_form(entry_id):
    entry = get_time_entry(entry_id)

    if not entry:
        flash("La imputación indicada no existe.", "danger")
        return redirect(url_for("entries.list_entries"))

    target_date = date.today() if request.args.get("for_today") == "1" else entry.entry_date

    form_data = {
        "activity_type": entry.activity_type,
        "request_id": entry.request_id or "",
        "request_title": entry.request_title or "",
        "entry_date": target_date.isoformat(),
        "start_time": request.args.get("start_time") or entry.start_time.strftime("%H:%M"),
        "end_time": request.args.get("end_time") or entry.end_time.strftime("%H:%M"),
        "project_id": str(entry.project_id),
        "category_id": str(entry.category_id),
        "subcategory_id": str(entry.subcategory_id),
        "driver_id": str(entry.driver_id),
        "description": entry.description,
    }

    return render_template(
        "entries/form.html",
        entry=None,
        form_data=form_data,
        errors=[],
        **_catalog_context(),
    )


@entry_bp.post("")
def create_entry():
    try:
        data = _parse_time_entry_form(request.form)
        create_time_entry(data)

        flash("Imputación creada correctamente.", "success")
        return _redirect_to_calendar_day(data["entry_date"])

    except (BusinessRuleError, ValueError) as exc:
        errors = exc.messages if isinstance(exc, BusinessRuleError) else ["Datos de formulario inválidos."]

        return render_template(
            "entries/form.html",
            entry=None,
            form_data=request.form,
            errors=errors,
            **_catalog_context(),
        ), 400


@entry_bp.get("/<int:entry_id>/edit")
def edit_entry_form(entry_id):
    entry = get_time_entry(entry_id)

    if not entry:
        flash("La imputación indicada no existe.", "danger")
        return redirect(url_for("entries.list_entries"))

    return render_template(
        "entries/form.html",
        entry=entry,
        form_data={},
        errors=[],
        **_catalog_context(),
    )


@entry_bp.post("/<int:entry_id>/edit")
def edit_entry(entry_id):
    try:
        data = _parse_time_entry_form(request.form)
        update_time_entry(entry_id, data)

        flash("Imputación actualizada correctamente.", "success")
        return _redirect_to_calendar_day(data["entry_date"])

    except (BusinessRuleError, ValueError) as exc:
        entry = get_time_entry(entry_id)
        errors = exc.messages if isinstance(exc, BusinessRuleError) else ["Datos de formulario inválidos."]

        return render_template(
            "entries/form.html",
            entry=entry,
            form_data=request.form,
            errors=errors,
            **_catalog_context(),
        ), 400


@entry_bp.post("/<int:entry_id>/delete")
def delete_entry_route(entry_id):
    try:
        delete_entry(entry_id)
        flash("Imputación eliminada correctamente.", "success")

    except BusinessRuleError as exc:
        for message in exc.messages:
            flash(message, "danger")

    return redirect(url_for("entries.list_entries"))
