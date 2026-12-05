from datetime import date, datetime

from .schema import NUMERIC_FIELDS, TEMPORAL_FIELDS

UPPERCASE_FIELDS = {
    "number",
    "account_number",
    "registration_number",
    "currency"
}


def normalize_record(record):
    normalized = {}

    for field, value in record.items():

        if value is None:
            normalized[field] = None
            continue

        if isinstance(value, str):
            value = value.strip()

            if not value:
                normalized[field] = None
                continue

            if field in UPPERCASE_FIELDS:
                value = value.upper()

        normalized[field] = value

    return normalized


def normalize_dataset(dataset):
    normalized_dataset = {}

    for category, files in dataset.items():
        normalized_dataset[category] = {}

        for file_name, records in files.items():
            normalized_dataset[category][file_name] = [
                normalize_record(record)
                for record in records
            ]

    return normalized_dataset

def convert_data_types(dataset):
    converted_dataset = normalize_dataset(dataset)

    for category, files in converted_dataset.items():

        for file_name, records in files.items():

            numeric_fields = NUMERIC_FIELDS.get(
                category, {}
            ).get(file_name, {})

            temporal_fields = TEMPORAL_FIELDS.get(
                category, {}
            ).get(file_name, {})

            for record in records:

                for field, rules in numeric_fields.items():
                    value = record.get(field)

                    if value is not None:
                        record[field] = rules["type"](value)

                for field, field_type in temporal_fields.items():
                    value = record.get(field)

                    if value is None:
                        continue

                    if field_type == "date":
                        record[field] = date.fromisoformat(value)

                    elif field_type == "datetime":
                        record[field] = datetime.fromisoformat(value)

    return converted_dataset

def assign_case_id(dataset, case_id):
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("Case ID must be a non-empty string")

    case_id = case_id.strip()

    assigned_dataset = {}

    for category, files in dataset.items():
        assigned_dataset[category] = {}

        for file_name, records in files.items():
            assigned_dataset[category][file_name] = [
                {**record, "case_id": case_id}
                for record in records
            ]

    return assigned_dataset