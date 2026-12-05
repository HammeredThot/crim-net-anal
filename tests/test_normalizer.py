import unittest
from datetime import date, datetime

from backend.app.data_processing.dataset_loader import load_dataset
from backend.app.data_processing.normalizer import (
    normalize_record,
    normalize_dataset,
    convert_data_types,
    assign_case_id
)


class TestNormalizer(unittest.TestCase):

    def setUp(self):
        self.dataset = load_dataset("data/case_001")

    def test_whitespace_removal(self):
        record = {"name": "  Arun Mehta  "}

        result = normalize_record(record)

        self.assertEqual(result["name"], "Arun Mehta")

    def test_uppercase_identifier(self):
        record = {"number": "  syn-phone-001  "}

        result = normalize_record(record)

        self.assertEqual(result["number"], "SYN-PHONE-001")

    def test_uppercase_currency(self):
        record = {"currency": " inr "}

        result = normalize_record(record)

        self.assertEqual(result["currency"], "INR")

    def test_empty_value_conversion(self):
        record = {"occupation": "   "}

        result = normalize_record(record)

        self.assertIsNone(result["occupation"])

    def test_integer_conversion(self):
        result = convert_data_types(self.dataset)

        person = result["nodes"]["persons"][0]
        call = result["relationships"]["calls"][0]
        transaction = result["relationships"]["transactions"][0]

        self.assertIsInstance(person["age"], int)
        self.assertIsInstance(call["duration_seconds"], int)
        self.assertIsInstance(transaction["amount_minor"], int)

    def test_datetime_conversion(self):
        result = convert_data_types(self.dataset)

        call = result["relationships"]["calls"][0]

        self.assertIsInstance(call["timestamp"], datetime)
        self.assertIsNotNone(call["timestamp"].utcoffset())

    def test_date_conversion(self):
        result = convert_data_types(self.dataset)

        ownership = result["relationships"]["ownerships"][0]

        self.assertIsInstance(ownership["since"], date)

    def test_optional_numeric_conversion(self):
        self.dataset["nodes"]["persons"][0]["age"] = ""

        result = convert_data_types(self.dataset)

        self.assertIsNone(result["nodes"]["persons"][0]["age"])

    def test_original_dataset_preserved(self):
        self.dataset["nodes"]["persons"][0]["name"] = "  Arun Mehta  "

        result = normalize_dataset(self.dataset)

        self.assertEqual(
            self.dataset["nodes"]["persons"][0]["name"],
            "  Arun Mehta  "
        )

        self.assertEqual(
            result["nodes"]["persons"][0]["name"],
            "Arun Mehta"
        )

    def test_original_data_types_preserved(self):
        result = convert_data_types(self.dataset)

        self.assertIsInstance(
            self.dataset["nodes"]["persons"][0]["age"], str
        )

        self.assertIsInstance(
            result["nodes"]["persons"][0]["age"], int
        )

    def test_case_id_assignment_to_nodes(self):
        result = assign_case_id(self.dataset, "case_001")

        for records in result["nodes"].values():
            for record in records:
                self.assertEqual(record["case_id"], "case_001")

    def test_case_id_assignment_to_relationships(self):
        result = assign_case_id(self.dataset, "case_001")

        for records in result["relationships"].values():
            for record in records:
                self.assertEqual(record["case_id"], "case_001")

    def test_case_id_whitespace_removal(self):
        result = assign_case_id(self.dataset, "  case_001  ")

        person = result["nodes"]["persons"][0]

        self.assertEqual(person["case_id"], "case_001")

    def test_empty_case_id(self):
        with self.assertRaises(ValueError):
            assign_case_id(self.dataset, "")

    def test_invalid_case_id_type(self):
        with self.assertRaises(ValueError):
            assign_case_id(self.dataset, 123)

    def test_case_id_original_dataset_preserved(self):
        result = assign_case_id(self.dataset, "case_001")

        original_person = self.dataset["nodes"]["persons"][0]
        processed_person = result["nodes"]["persons"][0]

        self.assertNotIn("case_id", original_person)
        self.assertEqual(processed_person["case_id"], "case_001")

if __name__ == "__main__":
    unittest.main()