"""Celery worker entry point: `celery -A make_celery worker --loglevel INFO`."""

from app import celery_app, flask_app

__all__ = ["celery_app", "flask_app"]
