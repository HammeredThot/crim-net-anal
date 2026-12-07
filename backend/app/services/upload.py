from pathlib import Path
from zipfile import ZipFile


MAX_UPLOAD_SIZE = 10 * 1024 * 1024
MAX_EXTRACTED_SIZE = 50 * 1024 * 1024
MAX_FILES = 50


ALLOWED_FILES = {
    "nodes/persons.csv",
    "nodes/organizations.csv",
    "nodes/phone_numbers.csv",
    "nodes/bank_accounts.csv",
    "nodes/vehicles.csv",
    "nodes/locations.csv",
    "relationships/calls.csv",
    "relationships/transactions.csv",
    "relationships/meetings.csv",
    "relationships/ownerships.csv",
    "relationships/employment.csv",
    "relationships/travel.csv",
    "relationships/location_records.csv",
    "relationships/associations.csv"
}

ALLOWED_DIRECTORIES = {
    "nodes/",
    "relationships/"
}


def extract_dataset(zip_path, destination):

    zip_path = Path(zip_path)
    destination = Path(destination).resolve()

    if zip_path.stat().st_size > MAX_UPLOAD_SIZE:
        raise ValueError("ZIP file exceeds 10 MB limit.")

    with ZipFile(zip_path, "r") as archive:

        members = archive.infolist()

        if len(members) > MAX_FILES:
            raise ValueError("ZIP contains too many entries.")

        total_size = sum(
            member.file_size for member in members
        )

        if total_size > MAX_EXTRACTED_SIZE:
            raise ValueError(
                "Extracted dataset exceeds 50 MB limit."
            )

        seen_files = set()

        for member in members:

            name = member.filename

            if member.is_dir():
                if name not in ALLOWED_DIRECTORIES:
                    raise ValueError("Unexpected ZIP directory.")
                continue

            if name not in ALLOWED_FILES:
                raise ValueError("Unexpected ZIP file.")

            if name in seen_files:
                raise ValueError("Duplicate ZIP file path.")

            if member.flag_bits & 1:
                raise ValueError("Encrypted ZIP files are not allowed.")

            seen_files.add(name)

        if seen_files != ALLOWED_FILES:
            raise ValueError("Required CSV files are missing.")

        extracted_size = 0

        for member in members:

            if member.is_dir():
                continue

            target = (destination / member.filename).resolve()

            if not target.is_relative_to(destination):
                raise ValueError("Unsafe ZIP file path.")

            if target.exists():
                raise ValueError("Duplicate ZIP file path.")

            target.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with archive.open(member) as source:
                with target.open("xb") as output:

                    while True:

                        chunk = source.read(64 * 1024)

                        if not chunk:
                            break

                        extracted_size += len(chunk)

                        if extracted_size > MAX_EXTRACTED_SIZE:
                            raise ValueError(
                                "Actual extracted size exceeds limit."
                            )

                        output.write(chunk)

    return destination