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


def list_active_projects():
    return Project.query.filter_by(active=True).order_by(Project.code.asc()).all()


def list_active_categories():
    return CostCategory.query.filter_by(active=True).order_by(CostCategory.name.asc()).all()


def list_active_subcategories():
    return CostSubcategory.query.filter_by(active=True).order_by(CostSubcategory.name.asc()).all()


def list_active_drivers():
    return Driver.query.filter_by(active=True).order_by(Driver.tag.asc()).all()
