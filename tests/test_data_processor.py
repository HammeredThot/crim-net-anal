import unittest
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.app.data_processing.pipeline import process_dataset


class TestDataProcessing(unittest.TestCase):

    def test_valid_dataset(self):
        result = process_dataset("data/case_001")

        self.assertEqual(result["report"]["status"], "success")
        self.assertEqual(result["report"]["error_count"], 0)
        self.assertEqual(result["report"]["total_files"], 14)
        self.assertEqual(result["report"]["total_nodes"], 98)
        self.assertEqual(result["report"]["total_relationships"], 322)
        self.assertEqual(result["report"]["total_records"], 420)
        self.assertIsNotNone(result["dataset"])

    def test_missing_dataset(self):
        with TemporaryDirectory() as temp_dir:
            missing_path = Path(temp_dir) / "case_missing"

            result = process_dataset(missing_path)

            self.assertEqual(result["report"]["status"], "failed")
            self.assertGreater(result["report"]["error_count"], 0)
            self.assertIsNone(result["dataset"])

    def test_missing_csv_file(self):
        with TemporaryDirectory() as temp_dir:
            case_path = Path(temp_dir) / "case_test"

            (case_path / "nodes").mkdir(parents=True)
            (case_path / "relationships").mkdir()

            result = process_dataset(case_path)

            self.assertEqual(result["report"]["status"], "failed")
            self.assertGreater(result["report"]["error_count"], 0)
            self.assertIsNone(result["dataset"])

    def test_pipeline_missing_single_file(self):
        with TemporaryDirectory() as temp_dir:
            case_path = Path(temp_dir) / "case_test"

            shutil.copytree("data/case_001", case_path)

            (case_path / "nodes" / "persons.csv").unlink()

            result = process_dataset(case_path)

            self.assertEqual(result["report"]["status"], "failed")
            self.assertGreater(result["report"]["error_count"], 0)
            self.assertIsNone(result["dataset"])

    def test_pipeline_malformed_csv(self):
        with TemporaryDirectory() as temp_dir:
            case_path = Path(temp_dir) / "case_test"

            shutil.copytree("data/case_001", case_path)

            file_path = case_path / "nodes" / "persons.csv"

            file_path.write_text(
                "id,name,name\nP001,Arun,Mehta\n",
                encoding="utf-8"
            )

            result = process_dataset(case_path)

            self.assertEqual(result["report"]["status"], "failed")
            self.assertGreater(result["report"]["error_count"], 0)
            self.assertIsNone(result["dataset"])

    def test_pipeline_missing_required_value(self):
        with TemporaryDirectory() as temp_dir:
            case_path = Path(temp_dir) / "case_test"

            shutil.copytree("data/case_001", case_path)

            file_path = case_path / "nodes" / "persons.csv"

            content = file_path.read_text(encoding="utf-8")
            content = content.replace("Arun Mehta", "", 1)

            file_path.write_text(content, encoding="utf-8")

            result = process_dataset(case_path)

            self.assertEqual(result["report"]["status"], "failed")
            self.assertGreater(result["report"]["error_count"], 0)
            self.assertIsNone(result["dataset"])

    def test_pipeline_invalid_reference(self):
        with TemporaryDirectory() as temp_dir:
            case_path = Path(temp_dir) / "case_test"

            shutil.copytree("data/case_001", case_path)

            file_path = case_path / "relationships" / "calls.csv"

            content = file_path.read_text(encoding="utf-8")
            content = content.replace("PH001", "PH999", 1)

            file_path.write_text(content, encoding="utf-8")

            result = process_dataset(case_path)

            self.assertEqual(result["report"]["status"], "failed")
            self.assertGreater(result["report"]["error_count"], 0)
            self.assertIsNone(result["dataset"])

    def test_pipeline_case_id_assignment(self):
        result = process_dataset("data/case_001")

        self.assertEqual(result["report"]["status"], "success")

        for files in result["dataset"].values():
            for records in files.values():
                for record in records:
                    self.assertEqual(record["case_id"], "case_001")

if __name__ == "__main__":
    unittest.main()