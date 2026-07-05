import importlib
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import async_parse_exploits


class MakeCeleryImportTest(unittest.TestCase):
    def test_make_celery_module_is_importable(self):
        module = importlib.import_module("make_celery")
        self.assertTrue(hasattr(module, "celery_app"))

    def test_parse_exploits_returns_empty_list_when_no_table_is_found(self):
        class FakeResponse:
            content = b"<html><body><p>No tables here</p></body></html>"

        with patch("app.main.requests.get", return_value=FakeResponse()):
            result = async_parse_exploits()

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
