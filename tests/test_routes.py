import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import flask_app


class RoutesTest(unittest.TestCase):
    def setUp(self):
        flask_app.config["TESTING"] = True
        self.client = flask_app.test_client()

    def test_healthz(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_send_email_rejects_missing_fields(self):
        response = self.client.post("/send_email", json={"email": "a@b.com"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("missing required field", response.get_json()["error"])

    def test_send_email_queues_task(self):
        with patch("app.routes.async_send_email.delay") as mock_delay:
            mock_delay.return_value.id = "task-123"
            response = self.client.post(
                "/send_email",
                json={"email": "a@b.com", "subject": "hi", "body": "test"},
            )

        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.get_json(), {"task_id": "task-123"})
        mock_delay.assert_called_once_with("a@b.com", "hi", "test")


if __name__ == "__main__":
    unittest.main()
