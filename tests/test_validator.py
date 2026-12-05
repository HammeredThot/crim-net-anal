import unittest

from backend.app.data_processing.dataset_loader import load_dataset
from backend.app.data_processing.validator import (
    validate_required_fields,
    validate_duplicate_ids,
    validate_unique_identifiers,
    validate_id_formats,
    validate_relationship_references,
    validate_symmetric_relationships,
    validate_numeric_fields,
    validate_temporal_fields,
    validate_date_ranges,
    validate_currencies
)


class TestValidator(unittest.TestCase):

    def setUp(self):
        self.dataset = load_dataset("data/case_001")

    def test_missing_required_name(self):
        self.dataset["nodes"]["persons"][0]["name"] = ""

        errors = validate_required_fields(self.dataset)

        self.assertEqual(len(errors), 1)
        self.assertIn("name", errors[0])

    def test_missing_required_sender(self):
        self.dataset["relationships"]["transactions"][0]["sender_id"] = ""

        errors = validate_required_fields(self.dataset)

        self.assertEqual(len(errors), 1)
        self.assertIn("sender_id", errors[0])

    def test_missing_optional_age(self):
        self.dataset["nodes"]["persons"][0]["age"] = ""

        errors = validate_required_fields(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_whitespace_only_name(self):
        self.dataset["nodes"]["persons"][0]["name"] = "   "

        errors = validate_required_fields(self.dataset)

        self.assertEqual(len(errors), 1)
        self.assertIn("name", errors[0])

    def test_duplicate_person_id(self):
        persons = self.dataset["nodes"]["persons"]

        persons.append(persons[0].copy())

        errors = validate_duplicate_ids(self.dataset)

        self.assertEqual(len(errors), 1)
        self.assertIn("Duplicate ID", errors[0])

    def test_conflicting_person_id(self):
        persons = self.dataset["nodes"]["persons"]

        conflicting_person = persons[0].copy()
        conflicting_person["name"] = "Different Person"

        persons.append(conflicting_person)

        errors = validate_duplicate_ids(self.dataset)

        self.assertEqual(len(errors), 1)
        self.assertIn("Conflicting ID", errors[0])

    def test_duplicate_relationship_id(self):
        calls = self.dataset["relationships"]["calls"]

        calls.append(calls[0].copy())

        errors = validate_duplicate_ids(self.dataset)

        self.assertEqual(len(errors), 1)
        self.assertIn("Duplicate ID", errors[0])

    def test_repeated_event_with_unique_id(self):
        calls = self.dataset["relationships"]["calls"]

        repeated_call = calls[0].copy()
        repeated_call["id"] = "C999"

        calls.append(repeated_call)

        errors = validate_duplicate_ids(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_duplicate_phone_number(self):
        phones = self.dataset["nodes"]["phone_numbers"]

        phones[1]["number"] = phones[0]["number"]

        errors = validate_unique_identifiers(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_duplicate_bank_account(self):
        accounts = self.dataset["nodes"]["bank_accounts"]

        accounts[1]["account_number"] = accounts[0]["account_number"]

        errors = validate_unique_identifiers(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_duplicate_vehicle_registration(self):
        vehicles = self.dataset["nodes"]["vehicles"]

        vehicles[1]["registration_number"] = (
            vehicles[0]["registration_number"]
        )

        errors = validate_unique_identifiers(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_duplicate_identifier_with_formatting(self):
        phones = self.dataset["nodes"]["phone_numbers"]

        phones[1]["number"] = (
            "  " + phones[0]["number"].lower() + "  "
        )

        errors = validate_unique_identifiers(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_person_id_prefix(self):
        self.dataset["nodes"]["persons"][0]["id"] = "X001"

        errors = validate_id_formats(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_id_length(self):
        self.dataset["nodes"]["organizations"][0]["id"] = "ORG1"

        errors = validate_id_formats(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_non_numeric_id_suffix(self):
        self.dataset["nodes"]["phone_numbers"][0]["id"] = "PHABC"

        errors = validate_id_formats(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_relationship_id(self):
        self.dataset["relationships"]["calls"][0]["id"] = "CALL001"

        errors = validate_id_formats(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_valid_extended_id(self):
        self.dataset["nodes"]["persons"][0]["id"] = "P1000"

        errors = validate_id_formats(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_nonexistent_caller(self):
        self.dataset["relationships"]["calls"][0]["caller_id"] = "PH999"

        errors = validate_relationship_references(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_wrong_caller_entity_type(self):
        self.dataset["relationships"]["calls"][0]["caller_id"] = "P001"

        errors = validate_relationship_references(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_nonexistent_transaction_receiver(self):
        self.dataset["relationships"]["transactions"][0]["receiver_id"] = "ACC999"

        errors = validate_relationship_references(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_meeting_location(self):
        self.dataset["relationships"]["meetings"][0]["location_id"] = "L999"

        errors = validate_relationship_references(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_missing_optional_meeting_location(self):
        self.dataset["relationships"]["meetings"][0]["location_id"] = ""

        errors = validate_relationship_references(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_reversed_meeting(self):
        meeting = self.dataset["relationships"]["meetings"][0]

        meeting["person1_id"] = "P002"
        meeting["person2_id"] = "P001"

        errors = validate_symmetric_relationships(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_self_meeting(self):
        meeting = self.dataset["relationships"]["meetings"][0]

        meeting["person1_id"] = "P001"
        meeting["person2_id"] = "P001"

        errors = validate_symmetric_relationships(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_reversed_association(self):
        association = self.dataset["relationships"]["associations"][0]

        association["source_id"] = "P002"
        association["target_id"] = "P001"

        errors = validate_symmetric_relationships(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_self_association(self):
        association = self.dataset["relationships"]["associations"][0]

        association["source_id"] = "P001"
        association["target_id"] = "P001"

        errors = validate_symmetric_relationships(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_valid_symmetric_relationships(self):
        errors = validate_symmetric_relationships(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_negative_age(self):
        self.dataset["nodes"]["persons"][0]["age"] = "-5"

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_non_numeric_age(self):
        self.dataset["nodes"]["persons"][0]["age"] = "abc"

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_negative_call_duration(self):
        self.dataset["relationships"]["calls"][0]["duration_seconds"] = "-10"

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_zero_transaction_amount(self):
        self.dataset["relationships"]["transactions"][0]["amount_minor"] = "0"

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_decimal_transaction_amount(self):
        self.dataset["relationships"]["transactions"][0]["amount_minor"] = "150.50"

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_integer_overflow(self):
        self.dataset["relationships"]["transactions"][0]["amount_minor"] = str(2**63)

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_zero_call_duration(self):
        self.dataset["relationships"]["calls"][0]["duration_seconds"] = "0"

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_missing_optional_numeric_value(self):
        self.dataset["nodes"]["persons"][0]["age"] = ""

        errors = validate_numeric_fields(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_invalid_calendar_date(self):
        self.dataset["relationships"]["ownerships"][0]["since"] = "2026-02-30"

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_date_format(self):
        self.dataset["relationships"]["ownerships"][0]["since"] = "01/01/2026"

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_timestamp(self):
        self.dataset["relationships"]["calls"][0]["timestamp"] = "invalid"

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_timestamp_without_timezone(self):
        self.dataset["relationships"]["calls"][0]["timestamp"] = "2026-01-01T10:00:00"

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_timestamp_hour(self):
        self.dataset["relationships"]["calls"][0]["timestamp"] = "2026-01-01T25:00:00+05:30"

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_timezone_minutes(self):
        self.dataset["relationships"]["calls"][0]["timestamp"] = "2026-01-01T10:00:00+05:99"

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_reversed_date_range(self):
        ownership = self.dataset["relationships"]["ownerships"][0]

        ownership["since"] = "2026-01-20"
        ownership["until"] = "2026-01-10"

        errors = validate_date_ranges(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_equal_start_and_end_dates(self):
        ownership = self.dataset["relationships"]["ownerships"][0]

        ownership["since"] = "2026-01-10"
        ownership["until"] = "2026-01-10"

        errors = validate_date_ranges(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_missing_optional_date(self):
        self.dataset["relationships"]["ownerships"][0]["until"] = ""

        errors = validate_temporal_fields(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_unsupported_currency(self):
        self.dataset["relationships"]["transactions"][0]["currency"] = "USD"

        errors = validate_currencies(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_invalid_currency_code(self):
        self.dataset["relationships"]["transactions"][0]["currency"] = "ABC"

        errors = validate_currencies(self.dataset)

        self.assertEqual(len(errors), 1)

    def test_lowercase_currency(self):
        self.dataset["relationships"]["transactions"][0]["currency"] = "inr"

        errors = validate_currencies(self.dataset)

        self.assertEqual(len(errors), 0)

    def test_currency_with_whitespace(self):
        self.dataset["relationships"]["transactions"][0]["currency"] = "  INR  "

        errors = validate_currencies(self.dataset)

        self.assertEqual(len(errors), 0)

if __name__ == "__main__":
    unittest.main()