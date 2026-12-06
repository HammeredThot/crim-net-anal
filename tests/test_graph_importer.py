import unittest
from unittest.mock import patch

from backend.app.database.importer import import_case


class TestGraphImporter(unittest.TestCase):

    @patch("backend.app.database.importer.get_driver")
    def test_missing_dataset(self, mock_driver):

        result = import_case("data/nonexistent_case")

        self.assertFalse(result["success"])
        self.assertIsNone(result["import_summary"])
        self.assertGreater(result["report"]["error_count"], 0)

        mock_driver.assert_not_called()

    @patch("backend.app.database.importer.get_driver")
    @patch("backend.app.database.importer.process_dataset")
    def test_invalid_dataset(self, mock_process, mock_driver):

        mock_process.return_value = {
            "dataset": None,
            "report": {
                "status": "failed",
                "error_count": 1
            }
        }

        result = import_case("data/case_test")

        self.assertFalse(result["success"])
        self.assertIsNone(result["import_summary"])

        mock_driver.assert_not_called()


if __name__ == "__main__":
    unittest.main()