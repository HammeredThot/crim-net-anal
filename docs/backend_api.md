# Backend API Documentation

## 1. Overview

The backend of the AI-Powered Criminal Network Analysis System is developed using FastAPI and Python.

It provides REST API endpoints for managing synthetic investigation datasets, retrieving entities and relationships, searching records, and generating graph data for frontend visualization.

## 2. Technology Stack

- Python
- FastAPI
- Uvicorn
- Neo4j
- Python-dotenv
- Python-multipart
- HTTPX2
- Unittest

## 3. Starting the Backend

### Prerequisites

- Python virtual environment activated.
- Project dependencies installed.
- Neo4j database running.
- Database credentials configured in the `.env` file.

### Start the API server

```powershell
python -m uvicorn backend.app.main:app --reload
```

### Local URLs

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI schema: http://127.0.0.1:8000/openapi.json

## 4. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API status |
| GET | `/health` | Database health check |
| GET | `/cases` | Retrieve available cases |
| GET | `/cases/{case_id}` | Retrieve case summary |
| GET | `/entities` | Retrieve, search and filter entities |
| GET | `/entities/{entity_id}` | Retrieve entity details |
| GET | `/entities/{entity_id}/connections` | Retrieve entity connections |
| GET | `/graph` | Retrieve graph nodes and edges |
| POST | `/upload` | Upload and import a dataset |
| GET | `/path` | Shortest path analysis |
| GET | `/analytics/centrality` | Centrality analysis |
| GET | `/analytics/transactions` | Financial transaction analysis |
| GET | `/analytics/financial-chains` | Financial chain detection |
| GET | `/timeline` | Timeline analysis |
| GET | `/analytics/communities` | Louvain community detection |
| GET | `/analytics/anomalies` | Statistical anomaly detection |
| POST | `/nlp/extract` | NLP information extraction |

## 5. Query Parameters

### GET /entities

- `case_id`: Required case identifier.
- `entity_type`: Optional entity label filter.
- `search`: Optional case-insensitive property search.

### GET /entities/{entity_id}

- `case_id`: Required case identifier.

### GET /entities/{entity_id}/connections

- `case_id`: Required case identifier.

### GET /graph

- `case_id`: Required case identifier.
- `relationship_type`: Optional relationship type filter.

## 6. Dataset Upload

The upload endpoint accepts multipart form data containing:

- `case_id`: A case identifier matching `case_[0-9]{3,9}`.
- `file`: A ZIP archive containing the required CSV dataset.

The ZIP archive must contain the six node CSV files and eight relationship CSV files in their respective `nodes/` and `relationships/` directories.

The uploaded dataset is validated, normalized and imported into Neo4j using the existing data processing pipeline and graph importer.

## 7. Upload Security

The upload service implements:

- Maximum ZIP file size of 10 MiB.
- Maximum extracted dataset size of 50 MiB.
- Maximum of 50 archive entries.
- Strict filename and directory allowlisting.
- Path traversal prevention.
- Duplicate file rejection.
- Encrypted ZIP rejection.
- Required CSV file verification.
- Extraction-time byte counting.
- Temporary file cleanup.
- Duplicate case ID rejection.
- Dataset validation before database import.

## 8. HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Dataset successfully imported |
| 400 | Invalid upload or case ID |
| 404 | Requested case or entity not found |
| 409 | Case ID already exists |
| 413 | Upload exceeds permitted size |
| 422 | Request or dataset validation failed |
| 503 | Database temporarily unavailable |

## 9. Database Integration

The application establishes a Neo4j driver during startup and closes it during shutdown using the FastAPI lifespan mechanism.

Case-specific queries use case identifiers to maintain logical separation between investigation datasets.

Cypher query parameters are used instead of directly inserting user input into queries.

Dataset imports use database transactions to prevent partial graph imports.

## 10. CORS Configuration

The backend permits requests from the following local frontend origins:

- http://localhost:5173
- http://127.0.0.1:5173
- http://localhost:4173
- http://127.0.0.1:4173

Supported cross-origin HTTP methods are GET and POST.

## 11. Automated Testing

Run upload service unit tests:

```powershell
python -m unittest tests.test_upload -v
```

Run API integration tests:

```powershell
$env:RUN_NEO4J_TESTS = "1"
python -m unittest tests.test_api -v
```

Run the complete project test suite:

```powershell
$env:RUN_NEO4J_TESTS = "1"
python -m unittest discover -s tests -v
```

Neo4j must be running when database integration tests are enabled.

## 12. Current Limitations

- Designed for local academic use.
- Synthetic or anonymized datasets only.
- No authentication or authorization implemented.
- No production-level HTTP request-body enforcement.
- Concurrent uploads are serialized within a single backend process. Multi-process protection is not implemented.
- Fixed dataset schema.
- Comprehensive production security auditing is pending.
- No audit logging or production-scale performance verification.

## 13. Ethical Usage

The system is intended for educational purposes and investigation decision support.

Graph relationships and analytical results do not establish criminal guilt. The system must not be used to make autonomous accusations or determine criminal responsibility.

## 14. Advanced Analytics and NLP

Network analytics operate on the selected investigation case.

- Shortest paths support directed and undirected exploration.
- Centrality analysis includes degree and betweenness centrality.
- Financial analysis supports transaction filtering and chronological same-currency chains.
- Timeline analysis supports temporal and relationship filtering.
- Community detection uses the Louvain algorithm.
- Anomaly detection uses configurable Z-score thresholds.
- NLP uses spaCy named entity recognition and rule-based relationship extraction.

The NLP endpoint accepts JSON containing a text field, with a maximum length of 20,000 characters.

NLP results are unverified and are not automatically inserted into Neo4j.

For complete endpoint parameters and response schemas, consult the live Swagger documentation at http://127.0.0.1:8000/docs.

## 15. Final Verification

- All 248 backend tests passed with database integration enabled.
- Frontend lint and production build passed.
- Python dependency consistency check passed.
- NLP processing reuses a single spaCy document per analysis.