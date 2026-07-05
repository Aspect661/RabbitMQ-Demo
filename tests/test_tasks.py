import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import flask_app
from app.tasks import async_parse_exploits


class ParseExploitsTaskTest(unittest.TestCase):
    def test_returns_empty_list_when_no_table_is_found(self):
        class FakeResponse:
            content = b"<html><body><p>No tables here</p></body></html>"

            def raise_for_status(self):
                pass

        with flask_app.app_context():
            with patch("app.tasks.requests.get", return_value=FakeResponse()):
                result = async_parse_exploits.run()

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
