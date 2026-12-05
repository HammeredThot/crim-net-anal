# Operation Orion — Synthetic Investigation Dataset

## 1. Overview

Operation Orion is a fictional investigation scenario created for the AI-Powered Criminal Network Analysis System.

The scenario involves suspected financial irregularities associated with a fictional logistics company, Orion Logistics, during January 2026.

The dataset contains ordinary business activities alongside relationship patterns intended for network exploration and analytical demonstrations.

All records are synthetic and are intended exclusively for educational, development and testing purposes.

## 2. Case Information

| Property | Value |
|---|---|
| Case ID | case_001 |
| Case name | Operation Orion |
| Scenario | Suspected financial fraud |
| Primary organization | Orion Logistics |
| Location | Navapur (fictional setting) |
| Investigation period | January 2026 |
| Dataset format | CSV |
| Dataset type | Synthetic |

## 3. Dataset Structure

The dataset is divided into two directories:

- `nodes/` — Entity records.
- `relationships/` — Connections and events involving entities.

### Entity Files

| File | Entity type | Records |
|---|---|---:|
| persons.csv | Person | 25 |
| organizations.csv | Organization | 6 |
| phone_numbers.csv | Phone Number | 30 |
| bank_accounts.csv | Bank Account | 15 |
| vehicles.csv | Vehicle | 12 |
| locations.csv | Location | 10 |
| **Total** | | **98** |

### Relationship Files

| File | Relationship type | Records |
|---|---|---:|
| calls.csv | CALLED | 80 |
| transactions.csv | TRANSFERRED | 75 |
| meetings.csv | MET | 20 |
| ownerships.csv | OWNS | 57 |
| employment.csv | WORKS_FOR | 20 |
| travel.csv | TRAVELED_TO | 25 |
| location_records.csv | LOCATED_AT | 30 |
| associations.csv | ASSOCIATED_WITH | 15 |
| **Total** | | **322** |

### Dataset Summary

- Entity types: 6
- Relationship types: 8
- CSV files: 14
- Total entities: 98
- Total relationships: 322
- Total records: 420

## 4. Data Conventions

- Every entity and relationship has a unique record ID within its respective category and case.
- IDs follow predefined prefixes and numeric suffixes.
- Relationship references must point to existing entities of compatible types.
- Dates use the YYYY-MM-DD format.
- Event timestamps use ISO 8601 format with timezone information.
- Transaction amounts are stored as integer paise.
- The supported transaction currency is INR.
- Empty optional fields represent missing or unknown information.
- Symmetric relationships follow canonical lexicographic ordering.
- Repeated events may have identical properties but must have distinct record IDs.
- Case IDs are assigned during data processing.

## 5. Intended Applications

The dataset supports the development and testing of:

- Interactive network visualization
- Entity search and exploration
- Relationship filtering
- Graph traversal and path finding
- Network centrality analysis
- Financial transaction exploration
- Timeline analysis
- Community detection
- Anomaly detection

## 6. Ethical and Usage Restrictions

This dataset does not contain real investigation records or actual personal financial or communication records.

Names and other details are fictional or illustrative. Any resemblance to actual individuals, organizations or events is coincidental.

Relationships, network centrality and unusual activity patterns must not be interpreted as proof of criminal involvement.

The application is intended as an analytical decision-support system, not an automated guilt determination or criminal prediction system.

## 7. Processing Requirements

The dataset must pass the data processing pipeline before being imported into the graph database.

Processing includes:

1. CSV loading.
2. Structural validation.
3. Required-field validation.
4. Duplicate and conflicting ID detection.
5. Unique identifier validation.
6. Relationship reference validation.
7. Numeric and temporal validation.
8. Currency validation.
9. Data normalization.
10. Data type conversion.
11. Case ID assignment.
12. Processing report generation.

Invalid datasets are rejected rather than partially accepted.

## 8. Development Status

The synthetic dataset and its processing pipeline were developed during Phase 3 of the AI-Powered Criminal Network Analysis System.

The Phase 3 automated testing suite contains 76 successfully executed tests.

Graph database integration is planned for Phase 4.

