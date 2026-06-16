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

    app.register_blueprint(main_bp)
    app.register_blueprint(entry_bp)

    return app
