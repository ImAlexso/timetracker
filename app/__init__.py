from flask import Flask

from config import Config
from app.extensions import db, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    from app import models  # noqa: F401

    migrate.init_app(app, db)

    from app.routes.main_routes import main_bp
    from app.routes.entry_routes import entry_bp
    from app.routes.catalog_routes import catalog_bp
    from app.routes.report_routes import report_bp
    from app.routes.export_routes import export_bp
    from app.routes.calendar_routes import calendar_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(entry_bp)
    app.register_blueprint(catalog_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(export_bp)
    app.register_blueprint(calendar_bp)

    return app
