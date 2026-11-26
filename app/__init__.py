"""Team Board: a small Flask app backed by PostgreSQL and Redis."""

import os

from flask import Flask

from . import db
from .routes import bp


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        APP_TITLE=os.environ.get("APP_TITLE", "Team Board"),
        DATABASE_URL=os.environ.get("DATABASE_URL", "postgresql://app:app@localhost:5432/app"),
        REDIS_URL=os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
    )
    if config:
        app.config.update(config)

    db.init_app(app)
    app.register_blueprint(bp)
    return app
