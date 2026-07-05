import logging

from flask import Flask

from app.celery_app import celery_init_app
from app.config import Config


def create_app() -> Flask:
    logging.basicConfig(level=logging.INFO)

    app = Flask("flask-queue")
    app.config.from_object(Config)
    app.config.from_prefixed_env()

    celery_init_app(app)

    from app.routes import bp

    app.register_blueprint(bp)

    return app


flask_app = create_app()
celery_app = flask_app.extensions["celery"]
