import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class MakeCeleryImportTest(unittest.TestCase):
    def test_make_celery_module_exposes_celery_app(self):
        import make_celery

        self.assertTrue(hasattr(make_celery, "celery_app"))
        self.assertTrue(hasattr(make_celery, "flask_app"))


if __name__ == "__main__":
    unittest.main()
