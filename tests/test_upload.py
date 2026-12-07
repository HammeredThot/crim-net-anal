import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from backend.app.services.upload import (
    extract_dataset,
    ALLOWED_FILES
)

from unittest.mock import patch
import warnings

from io import BytesIO

class TestUpload(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)
        self.zip_path = self.root / "dataset.zip"
        self.destination = self.root / "extracted"

    def create_zip(self, filenames):

        with ZipFile(self.zip_path, "w") as archive:
            for filename in filenames:
                archive.writestr(filename, "sample,data\n")

    def test_valid_zip(self):

        self.create_zip(ALLOWED_FILES)

        extract_dataset(
            self.zip_path,
            self.destination
        )

        files = list(self.destination.rglob("*.csv"))

        self.assertEqual(len(files), 14)

    def test_path_traversal(self):

        self.create_zip(
            ALLOWED_FILES | {"../unsafe.csv"}
        )

        with self.assertRaises(ValueError):
            extract_dataset(
                self.zip_path,
                self.destination
            )

        self.assertFalse(
            (self.root / "unsafe.csv").exists()
        )

    def test_unexpected_file(self):

        self.create_zip(
            ALLOWED_FILES | {"nodes/random.csv"}
        )

        with self.assertRaises(ValueError):
            extract_dataset(
                self.zip_path,
                self.destination
            )

    def test_missing_csv(self):

        self.create_zip(
            ALLOWED_FILES - {"nodes/persons.csv"}
        )

        with self.assertRaises(ValueError):
            extract_dataset(
                self.zip_path,
                self.destination
            )

    def test_invalid_extension(self):

        self.create_zip(
            ALLOWED_FILES | {"program.exe"}
        )

        with self.assertRaises(ValueError):
            extract_dataset(
                self.zip_path,
                self.destination
            )

    def test_too_many_entries(self):

        self.create_zip(
            [f"file_{i}.csv" for i in range(51)]
        )

        with self.assertRaisesRegex(
            ValueError,
            "too many entries"
        ):
            extract_dataset(
                self.zip_path,
                self.destination
            )

    def test_duplicate_file(self):

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)

            self.create_zip(
                list(ALLOWED_FILES) + ["nodes/persons.csv"]
            )

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate ZIP file path"
        ):
            extract_dataset(
                self.zip_path,
                self.destination
            )

    def test_upload_size_limit(self):

        self.create_zip(ALLOWED_FILES)

        with patch(
            "backend.app.services.upload.MAX_UPLOAD_SIZE",
            10
        ):
            with self.assertRaisesRegex(
                ValueError,
                "ZIP file exceeds"
            ):
                extract_dataset(
                    self.zip_path,
                    self.destination
                )

    def test_extracted_size_limit(self):

        self.create_zip(ALLOWED_FILES)

        with patch(
            "backend.app.services.upload.MAX_EXTRACTED_SIZE",
            10
        ):
            with self.assertRaisesRegex(
                ValueError,
                "Extracted dataset exceeds"
            ):
                extract_dataset(
                    self.zip_path,
                    self.destination
                )

    def test_actual_extracted_size_limit(self):

        self.create_zip(ALLOWED_FILES)

        with patch(
            "backend.app.services.upload.MAX_EXTRACTED_SIZE",
            1024
        ):
            with patch.object(
                ZipFile,
                "open",
                return_value=BytesIO(b"x" * 2048)
            ):
                with self.assertRaisesRegex(
                    ValueError,
                    "Actual extracted size exceeds limit"
                ):
                    extract_dataset(
                        self.zip_path,
                        self.destination
                    )

if __name__ == "__main__":
    unittest.main()