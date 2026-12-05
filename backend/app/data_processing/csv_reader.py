import csv
from pathlib import Path


def read_csv(file_path):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file, strict=True)

        headers = reader.fieldnames

        if not headers:
            raise ValueError(
                f"Missing CSV headers: {file_path}"
            )

        if any(not header.strip() for header in headers):
            raise ValueError(
                f"Empty column name: {file_path}"
            )

        if len(headers) != len(set(headers)):
            raise ValueError(
                f"Duplicate column names: {file_path}"
            )

        records = []

        for record in reader:

            if None in record:
                raise ValueError(
                    f"{file_path}, line {reader.line_num}: "
                    f"Extra columns detected"
                )

            if any(value is None for value in record.values()):
                raise ValueError(
                    f"{file_path}, line {reader.line_num}: "
                    f"Missing columns detected"
                )

            records.append(record)

    return records