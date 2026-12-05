# Data Processing Pipeline

## 1. Overview

The data processing pipeline is responsible for loading, validating, normalizing and preparing investigation datasets for graph database integration.

It acts as the intermediate layer between raw CSV datasets and the graph database.

The pipeline is designed to be reusable, modular and independent of the database and frontend.

## 2. Module Responsibilities

| Module | Responsibility |
|---|---|
| `csv_reader.py` | Reads CSV files and detects malformed CSV structures. |
| `dataset_loader.py` | Loads entity and relationship files into a structured Python dictionary. |
| `schema.py` | Defines dataset schemas, required fields, ID prefixes, relationship endpoints and validation rules. |
| `validator.py` | Validates dataset structure, values, identifiers and relationships. |
| `normalizer.py` | Cleans values, converts data types and assigns case IDs. |
| `report.py` | Generates processing summaries and error reports. |
| `pipeline.py` | Coordinates the complete data processing workflow. |

## 3. Processing Workflow

The pipeline executes the following operations in sequence:

1. Receive the dataset directory path.
2. Derive the case ID from the directory name.
3. Load entity and relationship CSV files.
4. Validate dataset structure.
5. Validate required fields and record identifiers.
6. Validate entity uniqueness and relationship references.
7. Validate symmetric relationship ordering.
8. Validate numeric fields, dates, timestamps and currencies.
9. Normalize textual values.
10. Convert numeric and temporal values into Python data types.
11. Assign case IDs to all records.
12. Generate the processing report.
13. Return the processed dataset and report.

If validation fails, normalization and subsequent processing are not performed.

## 4. Validation Rules

The validation layer checks for:

- Missing dataset files.
- Unexpected dataset files.
- Missing or unexpected columns.
- Empty datasets and malformed CSV files.
- Missing required values.
- Duplicate and conflicting record IDs.
- Duplicate entity-specific identifiers.
- Invalid ID formats.
- Nonexistent relationship references.
- Incompatible relationship endpoint types.
- Invalid symmetric relationship ordering.
- Symmetric self-relationships.
- Invalid numeric values.
- Integer overflow.
- Invalid dates and timestamps.
- Missing timestamp timezone information.
- Invalid date ranges.
- Unsupported currencies.

## 5. Normalization Rules

The normalization layer performs the following operations:

- Removes leading and trailing whitespace.
- Converts empty optional values to None.
- Converts phone identifiers to uppercase.
- Converts bank account identifiers to uppercase.
- Converts vehicle registration identifiers to uppercase.
- Converts currency codes to uppercase.
- Preserves the original capitalization of names.
- Converts numeric strings into integers.
- Converts date strings into Python date objects.
- Converts timestamp strings into timezone-aware Python datetime objects.
- Assigns case IDs to entities and relationships.

Normalization creates new records without modifying the original loaded dataset.

## 6. Pipeline Usage

Execute the following Python code from the project root:

```python
from backend.app.data_processing.pipeline import process_dataset

result = process_dataset("data/case_001")

print(result["report"])
```

The pipeline returns a dictionary containing two keys:

- `dataset` — The processed dataset, or None if processing fails.
- `report` — The processing summary and validation errors.

## 7. Processing Report

The processing report contains:

| Field | Description |
|---|---|
| status | Processing status: success or failed. |
| total_files | Number of loaded dataset files. |
| total_nodes | Number of loaded entity records. |
| total_relationships | Number of loaded relationship records. |
| total_records | Combined entity and relationship count. |
| node_counts | Record counts for individual entity files. |
| relationship_counts | Record counts for individual relationship files. |
| error_count | Number of detected errors. |
| errors | List of error messages. |

### Operation Orion Processing Results

| Metric | Result |
|---|---:|
| Status | success |
| CSV files | 14 |
| Entities | 98 |
| Relationships | 322 |
| Total records | 420 |
| Validation errors | 0 |

## 8. Error Handling

The pipeline rejects invalid datasets instead of returning partially processed records.

When processing fails:

- The report status is set to failed.
- Detected errors are included in the report.
- The returned dataset is None.

File access errors, malformed CSV errors and supported value conversion errors are handled by the pipeline.

If loading fails before the complete dataset is returned, report counts may be zero.

## 9. Automated Testing

The processing pipeline is tested using Python's built-in unittest framework.

### Test Coverage

| Test file | Responsibility |
|---|---|
| test_csv_reader.py | CSV reading and malformed file handling. |
| test_data_processor.py | Complete pipeline processing and failure handling. |
| test_validator.py | Individual dataset validation rules. |
| test_normalizer.py | Normalization, type conversion and case ID assignment. |

Run the complete testing suite from the project root:

```powershell
python -m unittest discover -s tests -v
```

### Phase 3 Test Results

- Total tests: 76
- Passed: 76
- Failed: 0
- Pass rate: 100%

The tests use in-memory modifications and temporary dataset copies to protect the original synthetic CSV files.

## 10. Current Limitations

- Only CSV datasets are supported.
- Datasets are loaded into memory.
- Only INR transactions are supported.
- Case IDs are derived from dataset directory names.
- Dataset schemas are predefined.
- Invalid datasets are rejected in their entirety.
- Database-level constraints and case isolation are not yet implemented.
- Automated tests cover selected scenarios and do not guarantee the absence of all defects.

## 11. Future Integration

During Phase 4, the processed dataset will be integrated with Neo4j.

The processing pipeline will serve as the validation and preparation layer before graph database insertion.

Future backend services will reuse this pipeline to process uploaded investigation datasets.

## 12. Development Status

Phase 3 — Synthetic Dataset and Data Processing

- CSV loading: Complete
- Dataset validation: Complete
- Data normalization: Complete
- Data type conversion: Complete
- Case ID assignment: Complete
- Processing reports: Complete
- Automated testing: Complete
- Neo4j integration: Pending Phase 4
