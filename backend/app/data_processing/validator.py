import re
from datetime import date, datetime

from .schema import (
    DATASET_SCHEMA,
    ID_PREFIXES,
    RELATIONSHIP_ENDPOINTS,
    SYMMETRIC_RELATIONSHIPS,
    NUMERIC_FIELDS,
    TEMPORAL_FIELDS,
    DATE_RANGE_FIELDS,
    SUPPORTED_CURRENCIES,
    MAX_INTEGER
)


def validate_structure(dataset):
    errors = []

    for category, schemas in DATASET_SCHEMA.items():
        if category not in dataset:
            errors.append(f"Missing category: {category}")
            continue

        files = dataset[category]

        for file_name in files:
            if file_name not in schemas:
                errors.append(
                    f"Unexpected file: {category}/{file_name}.csv"
                )

        for file_name, schema in schemas.items():
            file_label = f"{category}/{file_name}.csv"

            if file_name not in files:
                errors.append(f"Missing file: {file_label}")
                continue

            records = files[file_name]

            if not records:
                errors.append(f"No records found: {file_label}")
                continue

            expected_columns = set(schema["columns"])
            actual_columns = set(records[0].keys())

            missing_columns = expected_columns - actual_columns
            extra_columns = actual_columns - expected_columns

            if missing_columns:
                errors.append(
                    f"{file_label}: Missing columns "
                    f"{sorted(missing_columns)}"
                )

            if extra_columns:
                errors.append(
                    f"{file_label}: Unexpected columns "
                    f"{sorted(extra_columns)}"
                )

    return errors

def validate_required_fields(dataset):
    errors = []

    for category, schemas in DATASET_SCHEMA.items():
        files = dataset.get(category, {})

        for file_name, schema in schemas.items():
            records = files.get(file_name, [])
            file_label = f"{category}/{file_name}.csv"

            for row_number, record in enumerate(records, start=2):

                for field in schema["required"]:
                    value = record.get(field)

                    if value is None or not value.strip():
                        errors.append(
                            f"{file_label}, row {row_number}: "
                            f"Missing required value '{field}'"
                        )

    return errors

def validate_duplicate_ids(dataset):
    errors = []

    for category, files in dataset.items():
        seen_ids = {}

        for file_name, records in files.items():

            for row_number, record in enumerate(records, start=2):
                record_id = (record.get("id") or "").strip()

                if not record_id:
                    continue

                if record_id in seen_ids:
                    previous_file, previous_row, previous_record = (
                        seen_ids[record_id]
                    )

                    if previous_file == file_name and previous_record == record:
                        error_type = "Duplicate ID"
                    else:
                        error_type = "Conflicting ID"

                    errors.append(
                        f"{category}/{file_name}.csv, "
                        f"row {row_number}: "
                        f"{error_type} '{record_id}'. "
                        f"Previously found in "
                        f"{previous_file}.csv, row {previous_row}"
                    )

                else:
                    seen_ids[record_id] = (
                        file_name,
                        row_number,
                        record
                    )

    return errors

def validate_unique_identifiers(dataset):
    errors = []

    unique_fields = {
        "phone_numbers": "number",
        "bank_accounts": "account_number",
        "vehicles": "registration_number"
    }

    nodes = dataset.get("nodes", {})

    for file_name, field in unique_fields.items():
        records = nodes.get(file_name, [])
        seen_values = {}

        for row_number, record in enumerate(records, start=2):
            value = record.get(field)

            if value is None or not value.strip():
                continue

            value = value.strip().upper()

            if value in seen_values:
                previous_row = seen_values[value]

                errors.append(
                    f"nodes/{file_name}.csv, row {row_number}: "
                    f"Duplicate {field} '{value}'. "
                    f"Previously found in row {previous_row}"
                )

            else:
                seen_values[value] = row_number

    return errors

def validate_id_formats(dataset):
    errors = []

    for category, prefixes in ID_PREFIXES.items():
        files = dataset.get(category, {})

        for file_name, prefix in prefixes.items():
            records = files.get(file_name, [])

            pattern = rf"{prefix}[0-9]{{3,}}"

            for row_number, record in enumerate(records, start=2):
                record_id = record.get("id")

                if record_id is None or not record_id.strip():
                    continue

                if not re.fullmatch(pattern, record_id.strip()):
                    errors.append(
                        f"{category}/{file_name}.csv, row {row_number}: "
                        f"Invalid ID format '{record_id}'. "
                        f"Expected prefix '{prefix}' followed by "
                        f"at least three digits"
                    )

    return errors

def validate_relationship_references(dataset):
    errors = []
    entity_index = {}

    # Build an index of all existing entities
    for entity_type, records in dataset.get("nodes", {}).items():
        for record in records:
            entity_id = record.get("id")

            if entity_id and entity_id.strip():
                entity_index[entity_id.strip()] = entity_type

    # Validate relationship references
    relationships = dataset.get("relationships", {})

    for file_name, endpoints in RELATIONSHIP_ENDPOINTS.items():
        records = relationships.get(file_name, [])

        for row_number, record in enumerate(records, start=2):

            for field, allowed_types in endpoints.items():
                entity_id = record.get(field)

                if entity_id is None or not entity_id.strip():
                    continue

                entity_id = entity_id.strip()

                if entity_id not in entity_index:
                    errors.append(
                        f"relationships/{file_name}.csv, "
                        f"row {row_number}: "
                        f"'{field}' references nonexistent "
                        f"entity '{entity_id}'"
                    )

                elif entity_index[entity_id] not in allowed_types:
                    errors.append(
                        f"relationships/{file_name}.csv, "
                        f"row {row_number}: "
                        f"Invalid entity type for '{field}'. "
                        f"Entity '{entity_id}' belongs to "
                        f"'{entity_index[entity_id]}'. "
                        f"Expected {allowed_types}"
                    )

    return errors

def validate_symmetric_relationships(dataset):
    errors = []
    relationships = dataset.get("relationships", {})

    for file_name, fields in SYMMETRIC_RELATIONSHIPS.items():
        records = relationships.get(file_name, [])
        source_field, target_field = fields

        for row_number, record in enumerate(records, start=2):
            source_id = (record.get(source_field) or "").strip()
            target_id = (record.get(target_field) or "").strip()

            if not source_id or not target_id:
                continue

            file_label = f"relationships/{file_name}.csv"

            if source_id == target_id:
                errors.append(
                    f"{file_label}, row {row_number}: "
                    f"Self-link detected for '{source_id}'"
                )

            elif source_id > target_id:
                errors.append(
                    f"{file_label}, row {row_number}: "
                    f"Incorrect symmetric relationship ordering. "
                    f"'{source_id}' should come after '{target_id}'"
                )

    return errors

def validate_numeric_fields(dataset):
    errors = []

    for category, files in NUMERIC_FIELDS.items():

        for file_name, fields in files.items():
            records = dataset.get(category, {}).get(file_name, [])

            for row_number, record in enumerate(records, start=2):

                for field, rules in fields.items():
                    value = record.get(field)

                    if value is None or not str(value).strip():
                        continue

                    value = str(value).strip()
                    file_label = f"{category}/{file_name}.csv"

                    try:
                        if not re.fullmatch(r"-?[0-9]+", value):
                            raise ValueError("Invalid integer format")

                        numeric_value = rules["type"](value)

                    except (ValueError, TypeError):
                        errors.append(
                            f"{file_label}, row {row_number}: "
                            f"Invalid integer '{value}' for '{field}'"
                        )
                        continue

                    if numeric_value < rules["minimum"]:
                        errors.append(
                            f"{file_label}, row {row_number}: "
                            f"'{field}' must be at least "
                            f"{rules['minimum']}, got {numeric_value}"
                        )

                    elif numeric_value > MAX_INTEGER:
                        errors.append(
                            f"{file_label}, row {row_number}: "
                            f"'{field}' exceeds the maximum "
                            f"supported integer value"
                        )

    return errors

def validate_temporal_fields(dataset):
    errors = []

    for category, files in TEMPORAL_FIELDS.items():

        for file_name, fields in files.items():
            records = dataset.get(category, {}).get(file_name, [])

            for row_number, record in enumerate(records, start=2):

                for field, field_type in fields.items():
                    value = record.get(field)

                    if value is None or not value.strip():
                        continue

                    value = value.strip()
                    file_label = f"{category}/{file_name}.csv"

                    try:
                        if field_type == "date":
                            if not re.fullmatch(
                                r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
                                value
                            ):
                                raise ValueError("Expected YYYY-MM-DD")

                            date.fromisoformat(value)

                        elif field_type == "datetime":
                            if not re.fullmatch(
                                r"[0-9]{4}-[0-9]{2}-[0-9]{2}T"
                                r"[0-9]{2}:[0-9]{2}:[0-9]{2}"
                                r"(Z|[+-][0-9]{2}:[0-9]{2})",
                                value
                            ):
                                raise ValueError(
                                    "Expected ISO 8601 timestamp "
                                    "with timezone"
                                )

                            datetime.fromisoformat(value)

                    except ValueError as error:
                        errors.append(
                            f"{file_label}, row {row_number}: "
                            f"Invalid {field_type} '{value}' "
                            f"for '{field}': {error}"
                        )

    return errors

def validate_date_ranges(dataset):
    errors = []
    relationships = dataset.get("relationships", {})

    for file_name, fields in DATE_RANGE_FIELDS.items():
        records = relationships.get(file_name, [])
        start_field, end_field = fields

        for row_number, record in enumerate(records, start=2):
            start_value = (record.get(start_field) or "").strip()
            end_value = (record.get(end_field) or "").strip()

            if not start_value or not end_value:
                continue

            try:
                start_date = date.fromisoformat(start_value)
                end_date = date.fromisoformat(end_value)

            except ValueError:
                continue

            if end_date < start_date:
                errors.append(
                    f"relationships/{file_name}.csv, "
                    f"row {row_number}: "
                    f"End date '{end_value}' is earlier "
                    f"than start date '{start_value}'"
                )

    return errors

def validate_currencies(dataset):
    errors = []

    transactions = dataset.get(
        "relationships", {}
    ).get("transactions", [])

    for row_number, record in enumerate(transactions, start=2):
        currency = record.get("currency")

        if currency is None or not currency.strip():
            continue

        currency = currency.strip().upper()

        if currency not in SUPPORTED_CURRENCIES:
            errors.append(
                f"relationships/transactions.csv, "
                f"row {row_number}: "
                f"Unsupported currency '{currency}'. "
                f"Supported currencies: "
                f"{sorted(SUPPORTED_CURRENCIES)}"
            )

    return errors

def validate_dataset(dataset):
    errors = validate_structure(dataset)

    if errors:
        return errors

    validators = [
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
    ]

    for validator in validators:
        errors.extend(validator(dataset))

    return errors