"""Application configuration.

Values can be overridden with environment variables prefixed with ``FLASK_``,
e.g. ``FLASK_CELERY__BROKER=amqp://guest:guest@rabbitmq:5672`` (see
``Flask.config.from_prefixed_env``).
"""

import os


class Config:
    CELERY = {
        "broker_url": os.environ.get("CELERY_BROKER_URL", "amqp://localhost:5672"),
        "result_backend": os.environ.get("CELERY_RESULT_BACKEND", "rpc://"),
        "task_ignore_result": False,
    }
    EXPLOIT_DB_URL = os.environ.get(
        "EXPLOIT_DB_URL",
        "https://cve.mitre.org/data/refs/refmap/source-EXPLOIT-DB.html",
    )
    EXPLOIT_DB_ROW_LIMIT = int(os.environ.get("EXPLOIT_DB_ROW_LIMIT", "100"))
