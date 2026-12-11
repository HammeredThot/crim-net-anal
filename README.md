# AI-Powered Criminal Network Analysis System

A B.Tech Computer Science and Engineering final-year project for exploring synthetic investigation datasets using graph databases, network analytics, interactive visualization and AI-assisted information extraction.

## Project Objective

Transform structured investigation records into interconnected graph data and provide analytical tools for exploring relationships, identifying structural patterns and supporting human interpretation.

The application does not predict criminal behavior or determine guilt.

## Features

### Dataset Management
- CSV ingestion through ZIP uploads.
- Schema validation, normalization and type conversion.
- Entity reference and duplicate validation.
- Transactional Neo4j graph construction.
- Logical multi-case isolation.

### Interactive Network Exploration
- Dashboard and investigation case management.
- Entity search, filtering and detailed properties.
- Interactive graph visualization using Cytoscape.js.
- Node selection, highlighting, zoom and pan.
- Relationship type filtering.

### Network Analytics
- Directed and undirected shortest path analysis.
- Degree and betweenness centrality.
- Financial transaction analysis.
- Chronological financial chain detection.
- Timeline exploration and temporal graph filtering.

### AI-Assisted Analytics
- Louvain community detection.
- Z-score-based statistical anomaly detection.
- Named entity recognition using spaCy.
- Rule-based relationship extraction.
- Source evidence for extracted relationships.
- Human review of unverified NLP results.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API |
| Uvicorn | ASGI server |
| Neo4j | Graph database |
| Cypher | Graph query language |
| NetworkX | Graph analytics |
| spaCy | Natural language processing |
| React | Frontend development |
| JavaScript | Frontend programming |
| Cytoscape.js | Interactive graph visualization |
| Node.js and npm | Frontend development tooling |
| Vite | Development server and build tooling |
| ESLint | Frontend code quality |
| unittest | Automated backend testing |
| Git and GitHub | Version control |

## System Architecture

```text
Synthetic CSV Dataset
         |
         v
Data Validation and Normalization
         |
         v
Neo4j Graph Database
         |
         v
FastAPI Backend
    |          |
 NetworkX    spaCy
 Analytics     NLP
    |          |
    +----------+
         |
      REST API
         |
         v
React Frontend + Cytoscape.js
```

The NLP service processes submitted text independently of the graph database. Extracted information is not automatically inserted into Neo4j.

## Graph Data Model

### Entity Types

- Person
- Organization
- PhoneNumber
- BankAccount
- Vehicle
- Location

### Relationship Types

- CALLED
- TRANSFERRED
- MET
- OWNS
- WORKS_FOR
- TRAVELED_TO
- LOCATED_AT
- ASSOCIATED_WITH

Records are identified using case identifiers and record IDs.

## Synthetic Dataset

The repository includes the synthetic dataset case_001.

| Metric | Count |
|---|---:|
| Entity CSV files | 6 |
| Relationship CSV files | 8 |
| Entities | 98 |
| Relationships | 322 |
| Total records | 420 |

All investigation records are synthetic.

## Project Structure

```text
crim-net-anal/
    backend/
        app/
            data_processing/
            database/
            services/
            main.py
    frontend/
        src/
            components/
            pages/
            services/
    data/
        case_001/
            nodes/
            relationships/
    docs/
    learning/
    tests/
    .env.example
    .gitignore
    requirements.txt
    README.md
```

## Installation

### Prerequisites

- Python
- Node.js and npm
- Neo4j Desktop or a compatible local Neo4j instance
- Git

The project was developed and tested on Windows 11.

### 1. Clone the repository

```powershell
git clone https://github.com/HammeredThot/crim-net-anal.git
cd crim-net-anal
```

### 2. Set up Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Configure Neo4j

Create and start a local Neo4j database.

If an environment file does not already exist:

```powershell
Copy-Item .env.example .env
```

Configure the connection details:

```ini
NEO4J_URI=bolt://127.0.0.1:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password_here
NEO4J_DATABASE=neo4j
```

Replace the placeholder password with your database password.

Never commit the .env file.

### 4. Initialize the database

```powershell
python -m backend.app.database.connection
python -m backend.app.database.constraints
python -m backend.app.database.importer
```

### 5. Install frontend dependencies

```powershell
npm --prefix frontend ci
```

## Running the Application

Start Neo4j before starting the application.

### Terminal 1: Backend

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.app.main:app --reload
```

### Terminal 2: Frontend

```powershell
npm --prefix frontend run dev
```

Keep both terminals running.

| Service | Address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/health |
| Production preview | http://localhost:4173 |

## User Guide

1. Open the application dashboard.
2. Select an existing investigation case or upload a synthetic dataset.
3. Explore entities and relationships through the Network page.
4. Search for entities and inspect their properties.
5. Apply relationship filters or analytical tools.
6. Explore financial transactions and chronological events.
7. Identify structural communities and statistical anomalies.
8. Use the NLP page to extract information from synthetic text.
9. Interpret analytical results with appropriate human review.

### Dataset Upload

ZIP archives must contain the required six entity CSV files and eight relationship CSV files inside their respective nodes/ and relationships/ directories.

Case identifiers must match case_[0-9]{3,9}.

The application rejects invalid datasets, duplicate case identifiers and unsupported archive contents.

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | API status |
| GET | /health | Database health |
| GET | /cases | List cases |
| GET | /cases/{case_id} | Case summary |
| GET | /entities | Entity search and retrieval |
| GET | /entities/{entity_id} | Entity details |
| GET | /entities/{entity_id}/connections | Entity connections |
| GET | /graph | Graph data |
| POST | /upload | Dataset upload |
| GET | /path | Shortest path analysis |
| GET | /analytics/centrality | Centrality analysis |
| GET | /analytics/transactions | Transaction analysis |
| GET | /analytics/financial-chains | Financial chain detection |
| GET | /timeline | Timeline analysis |
| GET | /analytics/communities | Community detection |
| GET | /analytics/anomalies | Anomaly detection |
| POST | /nlp/extract | NLP information extraction |

Interactive API documentation is available through Swagger UI.

## Security and Reliability

- Environment-based database credentials.
- Parameterized Cypher queries.
- Case-specific graph retrieval.
- Database uniqueness constraints.
- Transaction rollback on import failure.
- ZIP path traversal prevention.
- Archive filename allowlisting.
- Upload size and extraction limits.
- Duplicate case prevention.
- Single-process upload concurrency protection.
- Local frontend CORS restrictions.
- No automatic database insertion of NLP results.

## Testing

Start Neo4j and execute:

```powershell
$env:RUN_NEO4J_TESTS = "1"
python -m unittest discover -s tests
npm --prefix frontend run lint
npm --prefix frontend run build
python -m pip check
```

### Final Automated Verification

| Verification | Result |
|---|---|
| Backend tests | 248 passed |
| Backend failures | 0 |
| Backend errors | 0 |
| Frontend ESLint | Passed |
| Production build | Passed |
| Python dependency consistency | Passed |
| Large JavaScript chunk warnings | None |

## Performance Optimization

### Frontend Code Splitting

The Network page is loaded on demand using React lazy loading.

| Metric | Before | After |
|---|---:|---:|
| Initial JavaScript bundle | 709.92 kB | 239.80 kB |
| Initial bundle size reduction | - | 66.22% |

The Cytoscape selection callback is stabilized using useCallback to avoid unnecessary graph reconstruction.

### NLP Processing

The spaCy document is processed once and reused for entity and relationship extraction.

| Metric | Before | After |
|---|---:|---:|
| Average execution time | 171.4 ms | 91.0 ms |
| Execution time reduction | - | 46.92% |
| Speedup | - | 1.88x |

The NLP results represent a local benchmark using synthetic text, ten executions and a preloaded model. The workloads are approximately comparable rather than identical.

## Limitations

- Intended for local academic use, not production deployment.
- Fixed CSV dataset schema.
- No authentication, authorization or audit logging.
- Logical case isolation is not user-level access control.
- Upload concurrency protection is limited to one backend process.
- No production-level request-body enforcement.
- Large-scale graph performance has not been benchmarked.
- NLP extraction may produce incorrect or incomplete results.
- Rule-based relationship extraction has limited contextual understanding.
- Statistical anomalies do not establish criminal activity.
- Financial chains do not prove that identical funds moved between accounts.
- Comprehensive production security auditing has not been performed.

## Ethical Considerations

- Use synthetic investigation records only.
- Do not store real personal or financial identifiers.
- Graph connections do not establish criminal involvement.
- Centrality, community membership and anomalies do not establish guilt.
- NLP results remain unverified until reviewed.
- The application supports human interpretation and does not make autonomous accusations.

## Future Enhancements

- Authentication and role-based access control.
- Audit logging.
- Additional dataset formats and graph schemas.
- Improved NLP relationship extraction.
- Explainable AI-assisted graph exploration.
- Large-scale graph performance optimization.
- Production deployment and security hardening.

## Additional Documentation

- [Backend API](docs/backend_api.md)
- [Graph Data Model](docs/graph_data_model.md)
- [Synthetic Dataset](data/case_001/README.md)
- [Data Processing](backend/app/data_processing/README.md)
- [Database Module](backend/app/database/README.md)
- [Frontend](frontend/README.md)

## Project Status

All core application features have been implemented.

Final documentation and academic submission preparation are in progress.

Developed as an individual B.Tech CSE final-year project.
