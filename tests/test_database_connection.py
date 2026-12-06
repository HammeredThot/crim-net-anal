import unittest
from unittest.mock import patch

from backend.app.database.connection import (
    get_driver,
    get_database_name
)


class TestDatabaseConnection(unittest.TestCase):

    @patch.dict("os.environ", {
        "NEO4J_DATABASE": "test_database"
    })
    def test_configured_database_name(self):
        self.assertEqual(
            get_database_name(),
            "test_database"
        )

    @patch.dict("os.environ", {}, clear=True)
    def test_default_database_name(self):
        self.assertEqual(
            get_database_name(),
            "neo4j"
        )

    @patch.dict("os.environ", {}, clear=True)
    def test_missing_credentials(self):
        with self.assertRaises(ValueError):
            get_driver()

    @patch.dict("os.environ", {
        "NEO4J_URI": "bolt://localhost:7687",
        "NEO4J_USERNAME": "test_user",
        "NEO4J_PASSWORD": "test_password"
    }, clear=True)
    @patch("backend.app.database.connection.GraphDatabase.driver")
    def test_driver_creation(self, mock_driver):

        result = get_driver()

        mock_driver.assert_called_once_with(
            "bolt://localhost:7687",
            auth=("test_user", "test_password")
        )

        self.assertIs(result, mock_driver.return_value)


if __name__ == "__main__":
    unittest.main()