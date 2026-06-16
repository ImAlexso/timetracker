from app.extensions import db
from app.models import Project, CostCategory, CostSubcategory, Driver


def get_project(project_id):
    return db.session.get(Project, project_id)


def get_category(category_id):
    return db.session.get(CostCategory, category_id)


def get_subcategory(subcategory_id):
    return db.session.get(CostSubcategory, subcategory_id)


def get_driver(driver_id):
    return db.session.get(Driver, driver_id)


def get_project_by_code(code):
    return Project.query.filter_by(code=code).first()


def get_category_by_project_and_name(project_id, name):
    return CostCategory.query.filter_by(
        project_id=project_id,
        name=name,
    ).first()


def get_subcategory_by_category_and_name(category_id, name):
    return CostSubcategory.query.filter_by(
        category_id=category_id,
        name=name,
    ).first()


def get_driver_by_subcategory_and_tag(subcategory_id, tag):
    return Driver.query.filter_by(
        subcategory_id=subcategory_id,
        tag=tag,
    ).first()


def list_projects():
    return Project.query.order_by(Project.code.asc()).all()


def list_categories():
    return (
        CostCategory.query
        .join(Project)
        .order_by(Project.code.asc(), CostCategory.name.asc())
        .all()
    )


def list_subcategories():
    return (
        CostSubcategory.query
        .join(CostCategory)
        .join(Project)
        .order_by(Project.code.asc(), CostCategory.name.asc(), CostSubcategory.name.asc())
        .all()
    )


def list_drivers():
    return (
        Driver.query
        .join(CostSubcategory)
        .join(CostCategory)
        .join(Project)
        .order_by(Project.code.asc(), CostSubcategory.name.asc(), Driver.tag.asc())
        .all()
    )


def list_active_projects():
    return Project.query.filter_by(active=True).order_by(Project.code.asc()).all()


def list_active_categories():
    return (
        CostCategory.query
        .filter_by(active=True)
        .join(Project)
        .order_by(Project.code.asc(), CostCategory.name.asc())
        .all()
    )


def list_active_subcategories():
    return (
        CostSubcategory.query
        .filter_by(active=True)
        .join(CostCategory)
        .join(Project)
        .order_by(Project.code.asc(), CostCategory.name.asc(), CostSubcategory.name.asc())
        .all()
    )


def list_active_drivers():
    return (
        Driver.query
        .filter_by(active=True)
        .join(CostSubcategory)
        .join(CostCategory)
        .join(Project)
        .order_by(Project.code.asc(), CostSubcategory.name.asc(), Driver.tag.asc())
        .all()
    )


def save(entity):
    db.session.add(entity)
    db.session.commit()
    return entity
