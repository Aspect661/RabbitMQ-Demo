# Flask + Celery + RabbitMQ: Async Task Queue Demo

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0-black.svg)](https://flask.palletsprojects.com/)
[![Celery](https://img.shields.io/badge/Celery-5.3-37814A.svg)](https://docs.celeryq.dev/)
[![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3.12-FF6600.svg)](https://www.rabbitmq.com/)

A small, production-shaped reference for offloading slow work from a Flask
request/response cycle onto background workers, using **RabbitMQ** as the
message broker and **Celery** as the task queue.

Two request patterns are demonstrated:

- **Fire-and-forget** — queue work and return immediately (`/send_email`)
- **Fire-and-poll** — queue work, get a task id back, and poll for the result
  (`/parse_exploits` + `/check_task/<id>`)

## Architecture

```
                 HTTP                         AMQP                         
   client  ─────────────────►  Flask  ─────────────────►  RabbitMQ  
                                  │        (task queue)        │        
                                  │                            │ delivers
                        writes/reads results                   ▼        
                                  │                        Celery worker
                                  └───────────◄───────────  (executes task)
                                     result backend (rpc)
```

| Component      | Role                                                             |
| --------------- | ---------------------------------------------------------------- |
| **Flask**       | HTTP API — accepts requests, enqueues Celery tasks, never blocks  |
| **RabbitMQ**    | Message broker — durable queue between the API and the workers   |
| **Celery**      | Worker pool — pulls tasks off the queue and executes them         |
| **Result backend** | `rpc://` — lets the API poll for a task's status/result later |

## Project layout

```
.
├── app/
│   ├── __init__.py      # application factory: builds Flask + Celery
│   ├── config.py        # env-driven configuration
│   ├── celery_app.py    # Celery/Flask app-context glue
│   ├── routes.py        # HTTP endpoints
│   └── tasks.py         # background tasks (send_email, parse_exploits)
├── make_celery.py       # celery worker entry point
├── tests/               # pytest/unittest suite
├── docker-compose.yml   # RabbitMQ + Flask + worker, one command
├── Dockerfile
├── requirements.txt
└── requirements-dev.txt
```

## Quickstart

### Option A — Docker Compose (recommended)

Brings up RabbitMQ, the Flask API, and a Celery worker together:

```bash
docker compose up --build
```

- API: [http://localhost:5000](http://localhost:5000)
- RabbitMQ management UI: [http://localhost:15672](http://localhost:15672) (guest/guest)

### Option B — Codespaces / devcontainer

This repository is Codespaces-ready — RabbitMQ is installed as a devcontainer
feature, so opening it in Codespaces gets you a running broker with no setup.

### Option C — Run locally

1. **Start RabbitMQ**

   ```bash
   docker run -it --rm --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3.12-management
   ```

   Or install it directly from the [RabbitMQ download docs](https://www.rabbitmq.com/download.html).

2. **Install dependencies**

   ```bash
   python -m venv venv && source venv/bin/activate
   pip install -r requirements-dev.txt
   ```

3. **Start the Celery worker**

   ```bash
   celery -A make_celery worker --loglevel INFO
   ```

   You should see both tasks registered on startup:

   ```
   [tasks]
     . tasks.parse_exploits
     . tasks.send_email
   ```

4. **Start the Flask app**

   ```bash
   flask --app app:flask_app run --reload
   ```

   Verify it's up at [http://localhost:5000](http://localhost:5000).

## API

### `GET /healthz`

Liveness check.

```bash
curl http://localhost:5000/healthz
# {"status": "ok"}
```

### `POST /send_email` — fire-and-forget

Queues a task and returns immediately; the actual "send" is simulated with a
5-second sleep in the worker.

```bash
curl -X POST http://localhost:5000/send_email \
  --header "Content-Type: application/json" \
  --data '{"email": "john.doe@example.org", "subject": "hi from Celery!", "body": "Just a test"}'
```

```json
{"task_id": "c1f1e6d2-6b7b-4e9e-9b6a-1f6a8e0b2c3d"}
```

Missing fields are rejected with `400`:

```bash
curl -X POST http://localhost:5000/send_email --data '{}' -H "Content-Type: application/json"
# {"error": "missing required field(s): email, subject, body"}
```

### `POST /parse_exploits` — fire-and-poll

Queues a task that scrapes MITRE's Exploit-DB reference map for CVE/exploit
id pairs, and returns a task id to poll.

```bash
curl -X POST http://localhost:5000/parse_exploits
# {"task_id": "a1b2c3d4-..."}
```

### `GET /check_task/<task_id>`

Poll for the status/result of any queued task.

```bash
curl http://localhost:5000/check_task/a1b2c3d4-...
```

```json
{
  "task_id": "a1b2c3d4-...",
  "task_status": "SUCCESS",
  "task_result": [["1", "CVE-2019-1622"], ["2", "CVE-2019-1623"]]
}
```

`task_status` follows Celery's standard states: `PENDING`, `STARTED`,
`RETRY`, `SUCCESS`, `FAILURE`.

## Configuration

All settings are overridable via environment variables (see `.env.example`):

| Variable                | Default                                        | Purpose                       |
| ------------------------ | ----------------------------------------------- | ------------------------------ |
| `CELERY_BROKER_URL`      | `amqp://localhost:5672`                         | RabbitMQ connection            |
| `CELERY_RESULT_BACKEND`  | `rpc://`                                        | Where task results are stored  |
| `EXPLOIT_DB_URL`         | MITRE Exploit-DB reference map                  | Source scraped by `/parse_exploits` |
| `EXPLOIT_DB_ROW_LIMIT`   | `100`                                           | Max rows parsed per run        |

## Testing

```bash
pip install -r requirements-dev.txt
pytest --cov=app
```

Tasks and routes are tested independently of a live broker: task functions
are invoked directly (`.run()`), and route tests mock `.delay()` so the
suite runs without RabbitMQ present.

## Resiliency notes

- Tasks are retried up to 3 times (10s backoff) on network failure — see
  `app/tasks.py`.
- The Celery `FlaskTask` base class wraps every task execution in a Flask
  application context, so tasks can safely use `current_app`, extensions,
  etc.
