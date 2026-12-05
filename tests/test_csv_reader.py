import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.app.data_processing.csv_reader import read_csv


class TestCSVReader(unittest.TestCase):

    def test_duplicate_headers(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "duplicate.csv"

            file_path.write_text(
                "id,name,name\nP001,Arun,Mehta\n",
                encoding="utf-8"
            )

            with self.assertRaisesRegex(
                ValueError, "Duplicate column names"
            ):
                read_csv(file_path)

    def test_missing_columns(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "missing.csv"

            file_path.write_text(
                "id,name,age\nP001,Arun\n",
                encoding="utf-8"
            )

            with self.assertRaisesRegex(
                ValueError, "Missing columns"
            ):
                read_csv(file_path)

    def test_extra_columns(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "extra.csv"

            file_path.write_text(
                "id,name,age\nP001,Arun,42,Extra\n",
                encoding="utf-8"
            )

            with self.assertRaisesRegex(
                ValueError, "Extra columns"
            ):
                read_csv(file_path)

    def test_empty_csv(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "empty.csv"

            file_path.write_text("", encoding="utf-8")

            with self.assertRaisesRegex(
                ValueError, "Missing CSV headers"
            ):
                read_csv(file_path)


if __name__ == "__main__":
    unittest.main()