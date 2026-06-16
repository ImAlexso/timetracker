from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.repositories.catalog_repository import (
    list_active_categories,
    list_active_subcategories,
    list_categories,
    list_drivers,
    list_projects,
    list_subcategories,
)
from app.services.catalog_service import (
    create_category,
    create_driver,
    create_project,
    create_subcategory,
)
from app.services.exceptions import BusinessRuleError


catalog_bp = Blueprint("catalogs", __name__, url_prefix="/catalogs")


def _parse_int(value):
    if value in (None, ""):
        return None

    return int(value)


@catalog_bp.get("")
def catalogs_index():
    return render_template(
        "catalogs/index.html",
        projects=list_projects(),
        categories=list_categories(),
        subcategories=list_subcategories(),
        drivers=list_drivers(),
        active_projects=list_projects(),
        active_categories=list_active_categories(),
        active_subcategories=list_active_subcategories(),
    )


@catalog_bp.post("/projects")
def create_project_route():
    try:
        create_project(request.form)
        flash("Proyecto creado correctamente.", "success")

    except BusinessRuleError as exc:
        for message in exc.messages:
            flash(message, "danger")

    return redirect(url_for("catalogs.catalogs_index"))


@catalog_bp.post("/categories")
def create_category_route():
    try:
        data = {
            "project_id": _parse_int(request.form.get("project_id")),
            "name": request.form.get("name"),
        }

        create_category(data)
        flash("Categoría creada correctamente.", "success")

    except BusinessRuleError as exc:
        for message in exc.messages:
            flash(message, "danger")

    return redirect(url_for("catalogs.catalogs_index"))


@catalog_bp.post("/subcategories")
def create_subcategory_route():
    try:
        data = {
            "category_id": _parse_int(request.form.get("category_id")),
            "name": request.form.get("name"),
        }

        create_subcategory(data)
        flash("Subcategoría creada correctamente.", "success")

    except (BusinessRuleError, ValueError) as exc:
        messages = exc.messages if isinstance(exc, BusinessRuleError) else ["Datos de formulario inválidos."]
        for message in messages:
            flash(message, "danger")

    return redirect(url_for("catalogs.catalogs_index"))


@catalog_bp.post("/drivers")
def create_driver_route():
    try:
        data = {
            "subcategory_id": _parse_int(request.form.get("subcategory_id")),
            "name": request.form.get("name"),
            "tag": request.form.get("tag"),
        }

        create_driver(data)
        flash("Driver creado correctamente.", "success")

    except (BusinessRuleError, ValueError) as exc:
        messages = exc.messages if isinstance(exc, BusinessRuleError) else ["Datos de formulario inválidos."]
        for message in messages:
            flash(message, "danger")

    return redirect(url_for("catalogs.catalogs_index"))
