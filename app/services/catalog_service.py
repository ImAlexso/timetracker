from app.models import Project, CostCategory, CostSubcategory, Driver
from app.repositories.catalog_repository import (
    get_category,
    get_category_by_project_and_name,
    get_driver_by_subcategory_and_tag,
    get_project,
    get_project_by_code,
    get_subcategory,
    get_subcategory_by_category_and_name,
    save,
)
from app.services.exceptions import BusinessRuleError


def create_project(data):
    code = (data.get("code") or "").strip()
    name = (data.get("name") or "").strip()
    project_type = (data.get("project_type") or "").strip()

    errors = []

    if not code:
        errors.append("El código del proyecto es obligatorio.")

    if not name:
        errors.append("El nombre del proyecto es obligatorio.")

    if project_type not in ("internal", "finalista"):
        errors.append("El tipo de proyecto debe ser internal o finalista.")

    if code and get_project_by_code(code):
        errors.append("Ya existe un proyecto con ese código.")

    if errors:
        raise BusinessRuleError(errors)

    project = Project(
        code=code,
        name=name,
        project_type=project_type,
        active=True,
    )

    return save(project)


def create_category(data):
    project_id = data.get("project_id")
    name = (data.get("name") or "").strip()

    errors = []

    if not project_id:
        errors.append("El proyecto de la categoría es obligatorio.")

    if not name:
        errors.append("El nombre de la categoría es obligatorio.")

    project = get_project(project_id) if project_id else None

    if project_id and not project:
        errors.append("El proyecto indicado no existe.")

    if project and not project.active:
        errors.append("El proyecto indicado está inactivo.")

    if project and name and get_category_by_project_and_name(project.id, name):
        errors.append("Ya existe una categoría con ese nombre para ese proyecto.")

    if errors:
        raise BusinessRuleError(errors)

    category = CostCategory(
        project_id=project.id,
        name=name,
        active=True,
    )

    return save(category)


def create_subcategory(data):
    category_id = data.get("category_id")
    name = (data.get("name") or "").strip()

    errors = []

    if not category_id:
        errors.append("La categoría padre es obligatoria.")

    if not name:
        errors.append("El nombre de la subcategoría es obligatorio.")

    category = get_category(category_id) if category_id else None

    if category_id and not category:
        errors.append("La categoría indicada no existe.")

    if category and not category.active:
        errors.append("La categoría indicada está inactiva.")

    if category and name and get_subcategory_by_category_and_name(category.id, name):
        errors.append("Ya existe una subcategoría con ese nombre dentro de esa categoría.")

    if errors:
        raise BusinessRuleError(errors)

    subcategory = CostSubcategory(
        category_id=category.id,
        name=name,
        active=True,
    )

    return save(subcategory)


def create_driver(data):
    subcategory_id = data.get("subcategory_id")
    name = (data.get("name") or "").strip()
    tag = (data.get("tag") or "").strip().upper()

    errors = []

    if not subcategory_id:
        errors.append("La subcategoría es obligatoria.")

    if not name:
        errors.append("El nombre del driver es obligatorio.")

    if not tag:
        errors.append("El tag del driver es obligatorio.")

    subcategory = get_subcategory(subcategory_id) if subcategory_id else None

    if subcategory_id and not subcategory:
        errors.append("La subcategoría indicada no existe.")

    if subcategory and not subcategory.active:
        errors.append("La subcategoría indicada está inactiva.")

    if subcategory and tag and get_driver_by_subcategory_and_tag(subcategory.id, tag):
        errors.append("Ya existe un driver con ese tag dentro de esa subcategoría.")

    if errors:
        raise BusinessRuleError(errors)

    driver = Driver(
        subcategory_id=subcategory.id,
        name=name,
        tag=tag,
        active=True,
    )

    return save(driver)
