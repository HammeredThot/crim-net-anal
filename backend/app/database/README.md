# Database Module

## Overview

The database module converts validated synthetic investigation datasets into a Neo4j property graph.

It supports case-specific graph construction, entity and relationship storage, duplicate prevention, and transactional importing.

## Module Structure

| File | Responsibility |
|---|---|
| `__init__.py` | Python package initialization |
| `connection.py` | Neo4j connection and environment configuration |
| `constraints.py` | Node and relationship uniqueness constraints |
| `importer.py` | Graph construction from processed datasets |

## Prerequisites

- Python virtual environment
- Neo4j Desktop
- Running local Neo4j instance
- Installed project dependencies

Install dependencies from the project root:

```powershell
pip install -r requirements.txt
```

## Environment Configuration

Copy `.env.example` to `.env` in the project root:

```powershell
Copy-Item .env.example .env
```

Configure the following environment variables:

- `NEO4J_URI`
- `NEO4J_USERNAME`
- `NEO4J_PASSWORD`
- `NEO4J_DATABASE`

Replace the placeholder password with your actual Neo4j password.

Never commit the `.env` file to version control.

## Database Connection

Verify connectivity:

```powershell
python -m backend.app.database.connection
```

## Database Constraints

Create the required uniqueness constraints:

```powershell
python -m backend.app.database.constraints
```

The database uses six node uniqueness constraints and eight relationship uniqueness constraints.

Uniqueness is based on the combination of `case_id` and `id`.

## Graph Import

Import the default synthetic dataset:

```powershell
python -m backend.app.database.importer
```

Expected results for `case_001`:

| Metric | Count |
|---|---:|
| Node types | 6 |
| Relationship types | 8 |
| Nodes | 98 |
| Relationships | 322 |
| Total records | 420 |

## Import Workflow

1. Load CSV files.
2. Validate dataset structure and records.
3. Normalize values and convert data types.
4. Assign case identifiers.
5. Create or update graph nodes.
6. Create or update graph relationships.
7. Commit the transaction.
8. Return the import summary.

Invalid datasets are rejected before database importing begins.

## Supported Features

- Case-specific entity identification
- Multi-case data isolation
- Parameterized Cypher queries
- Duplicate prevention using MERGE
- Preservation of distinct relationship events
- Numeric and temporal property storage
- Transaction rollback on import failure
- Integration with the data processing pipeline

## Testing

Run the standard test suite:

```powershell
python -m unittest discover -s tests -v
```

To include Neo4j integration tests, start the database and execute:

```powershell
$env:RUN_NEO4J_TESTS = "1"
python -m unittest discover -s tests -v
```

Disable integration testing afterward:

```powershell
Remove-Item Env:RUN_NEO4J_TESTS
```

Phase 4 regression testing completed successfully with 88 passing tests.

Integration tests cover connectivity, graph importing, duplicate prevention, case isolation, invalid dataset rejection, and transaction rollback.

## Current Limitations

- Repeated imports prevent duplication but do not automatically remove records deleted from source datasets.
- Changing the endpoints of an existing relationship is not currently supported.
- Relationship endpoint validation relies on the data processing module.
- Graph imports are performed within a single transaction, suitable for the current synthetic dataset size.
- Case isolation is logical and does not constitute user-level access control.
- Database exceptions are propagated to the calling application.

## Security and Ethical Considerations

- Use synthetic datasets only.
- Keep database credentials outside version control.
- Do not store real criminal investigation records.
- The system supports investigation-related data exploration and analysis.
- Graph relationships do not establish criminal involvement or guilt.

## Development Status

Phase 4 — Graph Database and Graph Construction.

The database module provides the foundation for the FastAPI backend planned in Phase 5.