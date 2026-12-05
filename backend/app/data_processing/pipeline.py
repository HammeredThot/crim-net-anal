import csv
from pathlib import Path

from .dataset_loader import load_dataset
from .validator import validate_dataset
from .normalizer import convert_data_types, assign_case_id
from .report import generate_report


def process_dataset(case_path):
    dataset = {}

    try:
        case_path = Path(case_path)
        case_id = case_path.name

        dataset = load_dataset(case_path)

        errors = validate_dataset(dataset)

        if errors:
            return {
                "dataset": None,
                "report": generate_report(dataset, errors)
            }

        processed_dataset = convert_data_types(dataset)

        processed_dataset = assign_case_id(
            processed_dataset,
            case_id
        )

        return {
            "dataset": processed_dataset,
            "report": generate_report(dataset, [])
        }

    except (OSError, ValueError, csv.Error) as error:
        return {
            "dataset": None,
            "report": generate_report(dataset, [str(error)])
        }