from pathlib import Path
from .csv_reader import read_csv


def load_dataset(case_path):
    case_path = Path(case_path)

    dataset = {
        "nodes": {},
        "relationships": {}
    }

    for category in dataset:
        folder_path = case_path / category

        if not folder_path.is_dir():
            raise FileNotFoundError(
                f"Folder not found: {folder_path}"
            )

        for file_path in sorted(folder_path.glob("*.csv")):
            dataset[category][file_path.stem] = read_csv(file_path)

    return dataset