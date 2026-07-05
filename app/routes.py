from celery.result import AsyncResult
from flask import Blueprint, request

from app.tasks import async_parse_exploits, async_send_email

bp = Blueprint("routes", __name__)

INDEX_HTML = """<html>
<head><title>Flask + Celery + RabbitMQ</title></head>
<body>
    <h2>A Flask app with Celery and RabbitMQ</h2>
    <p>POST to <code>/send_email</code> to simulate sending an email asynchronously:</p>
    <pre>curl -X POST --header "Content-Type: application/json" \\
    --data '{"email": "john.doe@example.org", "subject": "hi from Celery!", "body": "Just a test"}' \\
    http://localhost:5000/send_email</pre>
    <p>POST to <code>/parse_exploits</code> to scrape CVE/Exploit-DB references asynchronously:</p>
    <pre>curl -X POST http://localhost:5000/parse_exploits</pre>
    <p>GET <code>/check_task/&lt;task_id&gt;</code> to poll for a result.</p>
</body>
</html>"""


@bp.get("/")
def root():
    return INDEX_HTML


@bp.get("/healthz")
def healthz():
    return {"status": "ok"}


@bp.post("/send_email")
def send_email():
    payload = request.get_json(silent=True) or {}
    missing = [field for field in ("email", "subject", "body") if not payload.get(field)]
    if missing:
        return {"error": f"missing required field(s): {', '.join(missing)}"}, 400

    task = async_send_email.delay(payload["email"], payload["subject"], payload["body"])
    return {"task_id": task.id}, 202


@bp.post("/parse_exploits")
def parse_exploits():
    task = async_parse_exploits.delay()
    return {"task_id": task.id}, 202


@bp.get("/check_task/<task_id>")
def check_task(task_id):
    result = AsyncResult(task_id)
    task_result = str(result.result) if result.failed() else result.result
    return {
        "task_id": result.id,
        "task_status": result.status,
        "task_result": task_result,
    }
