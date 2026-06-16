from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from app.extensions import db
from app.models import Project, CostCategory, CostSubcategory, Driver


ROWS = [
    ("5925", "FS - SOPORTE INTERNO", "internal", "Soporte Interno", "Seguimiento y Gestión del Servicio", "Usuarios", "GEST"),
    ("5925", "FS - SOPORTE INTERNO", "internal", "Soporte Interno", "Formación", "Usuarios", "FORM"),
    ("5925", "FS - SOPORTE INTERNO", "internal", "Soporte Interno", "Seguimiento Equipo", "Usuarios", "GEST"),
    ("5925", "FS - SOPORTE INTERNO", "internal", "Soporte Interno", "Dailys", "Usuarios", "GEST"),
    ("5925", "FS - SOPORTE INTERNO", "internal", "Soporte Interno", "Servicios Generales", "Usuarios", "SGEN"),

    ("6269", "FS - PUESTO DE USUARIO", "internal", "Puesto de Usuario", "Google WorkSpace", "Usuarios", "GGLWS"),
    ("6269", "FS - PUESTO DE USUARIO", "internal", "Puesto de Usuario", "Microsoft 365, SharePoint, Teams", "Usuarios", "M365"),
    ("6269", "FS - PUESTO DE USUARIO", "internal", "Puesto de Usuario", "Soporte Usuario", "Usuarios", "USSUP"),

    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "Azure Firewall", "Servidores Azure", "AZFW"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "Azure VPN Gateway", "Servidores Azure", "AZVPN"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "Azure Bastion Host", "Servidores Azure", "AZBH"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "Azure Application Gateway", "Listeners Azure", "AZAGW"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "Azure DNS", "Servidores Azure", "AZDNS"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "Azure DDoS Protection", "Servidores Azure", "AZDOS"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "OnPremises Firewall", "Usuarios (60%) + Serv. Otros (40%)", "OPFW"),
    ("5921", "FS - PERIMETRO SEGURO", "internal", "Perimetro Seguro", "OnPremises Lineas Comunicaciones", "Usuarios (60%) + Serv. Otros (40%)", "OPCOM"),

    ("6270", "FS - ITSM", "internal", "ITSM", "Inventario", "Usuarios (40%) + Servidores (60%)", "INV"),
    ("6270", "FS - ITSM", "internal", "ITSM", "SMAX", "Usuarios (40%) + Servidores (60%)", "SMAX"),

    ("6271", "FS - SECURITY OPERATIONS", "internal", "Security Operations", "EDR - Defender for Business", "Usuarios", "EDRB"),
    ("6271", "FS - SECURITY OPERATIONS", "internal", "Security Operations", "EDR - Defender for Cloud", "Servidores Azure", "EDRC"),
    ("6271", "FS - SECURITY OPERATIONS", "internal", "Security Operations", "SOC - Cyrebro", "30% Corp. Resto 40/60 Usr/serv.", "SOC"),
    ("6271", "FS - SECURITY OPERATIONS", "internal", "Security Operations", "Mejora Seguridad", "100% Corporativo", "SECUR"),

    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Jenkins", "Jenkins", "JKS"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "GitLab", "GitLab", "GIT"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Nexus", "Nexus", "NEX"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Sonar", "Sonar", "SON"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Azure DevOps", "Usuarios", "AZDEV"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Azure Container Registry", "Usuarios", "AZCR"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Azure Kubernetes Service", "Usuarios", "AZAKS"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Wekan", "Usuarios", "WEK"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Mantis", "Mantis", "MANBT"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "GitHub", "Usuarios", "GITH"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Jenkins Seguridad", "Listeners Azure", "JKSSG"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "GitLab Seguridad", "Listeners Azure", "GITSG"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Nexus Seguridad", "Listeners Azure", "NEXSG"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Sonar Seguridad", "Listeners Azure", "SONSG"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Wekan Seguridad", "Listeners Azure", "WEKSG"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Mantis Seguridad", "Listeners Azure", "MANSG"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Seguimiento y Gestión del Servicio Cloud", "Usuarios", "GEST"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Seguimiento Equipo Cloud", "Usuarios", "GEST"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Desarrollo/Test", "100% Corporativo", "AZTEST"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Azure Functions", "Usuarios", "AZFUN"),
    ("5920", "FS - PROJECT MANAGEMENT & CI/CD", "internal", "PM & CI/CD", "Modulos de Terraform", "Usuarios", "TFRM"),

    ("5919", "FS - ITOM", "internal", "ITOM", "Zabbix", "Servidores", "ZBX"),
    ("5919", "FS - ITOM", "internal", "ITOM", "Grafana", "Servidores", "GRFN"),
    ("5919", "FS - ITOM", "internal", "ITOM", "Acronis", "Sin definir", "ACRON"),
    ("5919", "FS - ITOM", "internal", "ITOM", "Ansible", "Servidores", "ANSI"),
    ("5919", "FS - ITOM", "internal", "ITOM", "Microsoft Intune", "Sin definir", "INTU"),
]


def get_or_create_project(code, name, project_type):
    project = Project.query.filter_by(code=code).first()

    if not project:
        project = Project(
            code=code,
            name=name,
            project_type=project_type,
            active=True,
        )
        db.session.add(project)
        db.session.flush()

    return project


def get_or_create_category(project, name):
    category = CostCategory.query.filter_by(
        project_id=project.id,
        name=name,
    ).first()

    if not category:
        category = CostCategory(
            project_id=project.id,
            name=name,
            active=True,
        )
        db.session.add(category)
        db.session.flush()

    return category


def get_or_create_subcategory(category, name):
    subcategory = CostSubcategory.query.filter_by(
        category_id=category.id,
        name=name,
    ).first()

    if not subcategory:
        subcategory = CostSubcategory(
            category_id=category.id,
            name=name,
            active=True,
        )
        db.session.add(subcategory)
        db.session.flush()

    return subcategory


def get_or_create_driver(subcategory, name, tag):
    driver = Driver.query.filter_by(
        subcategory_id=subcategory.id,
        tag=tag,
    ).first()

    if not driver:
        driver = Driver(
            subcategory_id=subcategory.id,
            name=name,
            tag=tag,
            active=True,
        )
        db.session.add(driver)
        db.session.flush()

    return driver


def run():
    app = create_app()

    with app.app_context():
        for code, project_name, project_type, category_name, subcategory_name, driver_name, tag in ROWS:
            project = get_or_create_project(code, project_name, project_type)
            category = get_or_create_category(project, category_name)
            subcategory = get_or_create_subcategory(category, subcategory_name)
            get_or_create_driver(subcategory, driver_name, tag)

        db.session.commit()

        print("Seeds cargados correctamente.")
        print(f"Proyectos: {Project.query.count()}")
        print(f"Categorías: {CostCategory.query.count()}")
        print(f"Subcategorías: {CostSubcategory.query.count()}")
        print(f"Drivers: {Driver.query.count()}")


if __name__ == "__main__":
    run()
