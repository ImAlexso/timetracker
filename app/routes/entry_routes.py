from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.repositories.catalog_repository import (
    list_active_categories,
    list_active_drivers,
    list_active_projects,
    list_active_subcategories,
)
from app.repositories.time_entry_repository import get_time_entry, list_time_entries
from app.services.exceptions import BusinessRuleError
from app.services.time_entry_service import (
    create_time_entry,
    delete_entry,
    update_time_entry,
)


entry_bp = Blueprint("entries", __name__, url_prefix="/entries")


def _parse_int(value):
    if value in (None, ""):
        return None

    return int(value)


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
        "projects": list_active_projects(),
        "categories": list_active_categories(),
        "subcategories": list_active_subcategories(),
        "drivers": list_active_drivers(),
    }


@entry_bp.get("")
def list_entries():
    entries = list_time_entries()

    return render_template(
        "entries/list.html",
        entries=entries,
    )


@entry_bp.get("/new")
def new_entry():
    form_data = {}

    if request.args.get("entry_date"):
        form_data["entry_date"] = request.args.get("entry_date")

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
        return redirect(url_for("entries.list_entries"))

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
        return redirect(url_for("entries.list_entries"))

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
