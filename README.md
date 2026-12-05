# Criminal Network Analysis System

An AI-powered system for analysing criminal networks
using graph analysis and data visualization.

## Project Components

- Backend: Python and FastAPI
- Frontend: React
- Database: Neo4j
- Graph Analysis: NetworkX

## Project Status

Currently in the environment setup phase.

## Phase 3 — Synthetic Dataset and Data Processing

### Completed Components

- Synthetic investigation scenario: Operation Orion.
- Six entity types and eight relationship types.
- Fourteen structured CSV files.
- Reusable CSV reading and dataset loading modules.
- Schema-based dataset validation.
- Duplicate and conflicting identifier detection.
- Relationship reference and endpoint validation.
- Numeric, temporal and currency validation.
- Data normalization and type conversion.
- Case ID assignment.
- Automated processing reports.
- Comprehensive automated testing.

### Dataset Summary

| Metric | Count |
|---|---:|
| Entity types | 6 |
| Relationship types | 8 |
| CSV files | 14 |
| Entities | 98 |
| Relationships | 322 |
| Total records | 420 |
| Validation errors | 0 |

### Data Processing Architecture

```text
Synthetic CSV Dataset
        |
        v
CSV Reader and Dataset Loader
        |
        v
Schema Validation
        |
        v
Data Normalization
        |
        v
Data Type Conversion
        |
        v
Case ID Assignment
        |
        v
Processed Dataset and Report
```

### Automated Testing

The data processing pipeline is tested using Python's built-in unittest framework.

```powershell
python -m unittest discover -s tests -v
```

| Metric | Result |
|---|---:|
| Total tests | 76 |
| Passed | 76 |
| Failed | 0 |
| Pass rate | 100% |

### Additional Documentation

- [Operation Orion — Synthetic Dataset](data/case_001/README.md)
- [Data Processing Pipeline](backend/app/data_processing/README.md)

### Development Progress

| Phase | Description | Status |
|---|---|---|
| Phase 0 | Environment and project setup | Completed |
| Phase 1 | Programming foundations | Completed |
| Phase 2 | Graph theory and data modelling | Completed |
| Phase 3 | Synthetic dataset and data processing | Completed |
| Phase 4 | Neo4j graph database integration | Pending |
| Phase 5 | FastAPI backend development | Pending |
| Phase 6 | React frontend development | Pending |
| Phase 7 | Interactive graph visualization | Pending |
| Phase 8 | Network analytics and timeline | Pending |
| Phase 9 | Advanced AI/ML features | Pending |
| Phase 10 | Testing, security and finalization | Pending |

### Next Development Phase

Phase 4 will focus on Neo4j installation, database configuration, graph constraints, processed dataset ingestion and graph query execution.