# AI-Powered Criminal Network Analysis System

A B.Tech Computer Science and Engineering final-year project designed to explore and analyse synthetic investigation datasets using graph databases, network analysis, interactive visualisation, and planned AI-assisted analytical features.

## Project Objective

The system converts structured investigation-related data into a graph of interconnected entities and relationships, enabling users to explore connections, identify patterns, and perform network analysis.

The system is intended for decision support, not automated criminal identification or determination of guilt.

## Current Development Status

Phase 4 — Graph Database and Graph Construction completed and tested.

## Implemented Features

- Structured synthetic investigation datasets
- CSV data ingestion
- Dataset schema validation
- Missing value and duplicate detection
- Entity reference validation
- Data normalization and type conversion
- Data processing reports
- Neo4j database integration
- Automated graph construction
- Node and relationship uniqueness constraints
- Multi-case data isolation
- Duplicate prevention during repeated imports
- Transaction rollback on import failure
- Automated unit and integration testing

## Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python | Core programming language | Implemented |
| Neo4j | Graph database | Implemented |
| Cypher | Graph query language | Implemented |
| CSV | Dataset storage and ingestion | Implemented |
| python-dotenv | Environment configuration | Implemented |
| unittest | Automated testing | Implemented |
| FastAPI | Backend REST API | Planned |
| React | Frontend application | Planned |
| Cytoscape.js | Interactive graph visualisation | Planned |
| NetworkX | Network analysis | Planned |
| Git and GitHub | Version control | In use |

## System Architecture

The planned end-to-end architecture is:

```text
Synthetic CSV Dataset
        |
        v
Data Processing and Validation
        |
        v
Data Normalization
        |
        v
Neo4j Graph Database
        |
        v
FastAPI Backend
        |
        v
React Frontend + Cytoscape.js
```

The data processing and graph database layers are currently implemented. The API and frontend layers will be developed in subsequent phases.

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

Entities and relationships are identified using a combination of `case_id` and `id`.

## Synthetic Dataset

The project currently includes a synthetic investigation dataset named `case_001`.

| Metric | Count |
|---|---:|
| CSV files | 14 |
| Entity types | 6 |
| Relationship types | 8 |
| Nodes | 98 |
| Relationships | 322 |
| Total records | 420 |

All investigation data used in this project is synthetic.

## Project Structure

```text
crim-net-anal/
├── backend/
│   └── app/
│       ├── data_processing/
│       │   ├── csv_reader.py
│       │   ├── dataset_loader.py
│       │   ├── normalizer.py
│       │   ├── pipeline.py
│       │   ├── report.py
│       │   ├── schema.py
│       │   ├── validator.py
│       │   └── README.md
│       └── database/
│           ├── connection.py
│           ├── constraints.py
│           ├── importer.py
│           └── README.md
├── data/
│   └── case_001/
│       ├── nodes/
│       ├── relationships/
│       └── README.md
├── docs/
│   └── graph_data_model.md
├── learning/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/HammeredThot/crim-net-anal.git
cd crim-net-anal
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Activate the Virtual Environment

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure Neo4j

Install Neo4j Desktop, create a local Neo4j instance, and start it.

Create an environment configuration file if one does not already exist:

```powershell
Copy-Item .env.example .env
```

Configure the Neo4j connection details in `.env`:

```ini
NEO4J_URI=bolt://127.0.0.1:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password_here
NEO4J_DATABASE=neo4j
```

Replace the placeholder password with your actual database password.

Never commit the `.env` file to GitHub.

## Running the Database Module

### Verify Database Connectivity

```powershell
python -m backend.app.database.connection
```

### Create Database Constraints

```powershell
python -m backend.app.database.constraints
```

### Import the Synthetic Dataset

```powershell
python -m backend.app.database.importer
```

The default dataset import should produce 98 nodes and 322 relationships.

### Visualise the Graph

Execute the following Cypher query in Neo4j:

```cypher
MATCH (n)-[r]->(m)
WHERE n.case_id = "case_001"
  AND r.case_id = "case_001"
  AND m.case_id = "case_001"
RETURN n, r, m
LIMIT 500;
```

## Automated Testing

Run the standard test suite:

```powershell
python -m unittest discover -s tests -v
```

To include database integration tests, start Neo4j and execute:

```powershell
$env:RUN_NEO4J_TESTS = "1"
python -m unittest discover -s tests -v
```

Disable integration testing afterward:

```powershell
Remove-Item Env:RUN_NEO4J_TESTS
```

### Latest Test Results

| Metric | Result |
|---|---:|
| Total tests | 88 |
| Passed | 88 |
| Failures | 0 |
| Errors | 0 |
| Skipped | 0 |
| Pass rate | 100% |

## Development Roadmap

- [x] Phase 0 — Environment Setup and Version Control
- [x] Phase 1 — Programming Foundations
- [x] Phase 2 — Graph Theory and Data Modelling
- [x] Phase 3 — Synthetic Dataset and Data Processing
- [x] Phase 4 — Graph Database and Graph Construction
- [ ] Phase 5 — FastAPI Backend Development
- [ ] Phase 6 — React Frontend Development
- [ ] Phase 7 — Interactive Graph Visualisation
- [ ] Phase 8 — Network Analysis and Timeline Exploration
- [ ] Phase 9 — Selected AI and Machine Learning Features
- [ ] Phase 10 — Testing, Documentation and Final Submission

## Current Limitations

- The application does not yet have a REST API or web interface.
- Advanced network analysis and AI features are not yet implemented.
- Repeated imports do not automatically delete records removed from source datasets.
- Changing the endpoints of existing relationships is not currently supported.
- Logical case isolation does not provide user-level access control.

## Additional Documentation

- [Graph Data Model](docs/graph_data_model.md)
- [Synthetic Dataset](data/case_001/README.md)
- [Data Processing Module](backend/app/data_processing/README.md)
- [Database Module](backend/app/database/README.md)

## Ethical and Security Considerations

- Only synthetic investigation datasets are used.
- Database credentials are excluded from version control.
- The system does not predict criminal behaviour or determine guilt.
- Connections between entities do not establish criminal involvement.
- Analytical results are intended to support human interpretation and decision-making.

## Project Status

Under active development as an individual B.Tech CSE final-year project.

## Phase 5 — FastAPI Backend Development

**Status: Completed**

### Implemented Features

- REST API using FastAPI.
- Uvicorn development server.
- Automatic Swagger and OpenAPI documentation.
- Neo4j connection lifecycle management.
- Database health monitoring.
- Case listing and case summaries.
- Entity retrieval, searching and filtering.
- Entity details and relationship exploration.
- Graph retrieval and relationship filtering.
- ZIP-based CSV dataset upload.
- Dataset validation and transactional graph import.
- Duplicate case prevention.
- Upload security and size restrictions.
- HTTP error handling.
- CORS configuration for React frontend integration.

### Backend Structure

```text
backend/
└── app/
    ├── __init__.py
    ├── main.py
    ├── data_processing/
    ├── database/
    └── services/
        ├── __init__.py
        └── upload.py
```

### Running the Backend

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the Neo4j database using Neo4j Desktop.

Start the FastAPI server:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Access the application:

- Backend: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status |
| GET | `/health` | Database health |
| GET | `/cases` | List investigation cases |
| GET | `/cases/{case_id}` | Case summary |
| GET | `/entities` | Entity retrieval and search |
| GET | `/entities/{entity_id}` | Entity details |
| GET | `/entities/{entity_id}/connections` | Entity relationships |
| GET | `/graph` | Graph visualization data |
| POST | `/upload` | Dataset upload and import |

### Automated Testing

Phase 5 introduces:

- 25 API integration tests.
- 10 upload service unit tests.
- 35 additional automated tests.

Run the complete test suite with Neo4j integration enabled:

```powershell
$env:RUN_NEO4J_TESTS = "1"
python -m unittest discover -s tests -v
```

Run database-independent tests:

```powershell
$env:RUN_NEO4J_TESTS = "0"
python -m unittest discover -s tests -v
```

### Documentation

See [Backend API Documentation](docs/backend_api.md) for endpoint details, query parameters, upload requirements, security mechanisms and current limitations.

### Next Phase

Phase 6 — React Frontend Development.

The frontend will communicate with the FastAPI backend and provide an interactive interface for exploring synthetic investigation networks.
## Phase 6 - React Frontend

### Implemented Features

- Responsive application layout and sidebar navigation.
- Dashboard with case, entity and relationship statistics.
- Investigation case listing and case details.
- Entity search and entity type filtering.
- Entity properties and relationship details panel.
- Dataset ZIP upload with validation and error handling.
- Automatic case-list refresh after successful uploads.
- Reusable loading and error components.
- Retry mechanism for failed case-list requests.

### Running the Full Application

1. Start the Neo4j database.
2. Activate the Python virtual environment.
3. Start the FastAPI backend:

       python -m uvicorn backend.app.main:app --reload

4. Open another terminal and start the React frontend:

       cd frontend
       npm ci
       npm run dev

5. Open http://localhost:5173 in a browser.

### Application Services

| Service | Address |
|---------|---------|
| React Development Server | http://localhost:5173 |
| React Production Preview | http://localhost:4173 |
| FastAPI Backend | http://127.0.0.1:8000 |
| Swagger API Documentation | http://127.0.0.1:8000/docs |
| Neo4j Bolt Connection | bolt://localhost:7687 |

### Testing

- Backend regression suite: 123 tests passed.
- Frontend production build: successful.
- CORS tests cover development and production preview origins.
- Manual frontend integration testing.

### Frontend Documentation

See [Frontend README](frontend/README.md) for installation,
architecture, features and build instructions.

### Next Phase

Phase 7 will introduce interactive network graph visualization
using Cytoscape.js and complete the initial end-to-end MVP.


## Phase 7 - Interactive Network Visualization and MVP

Status: Completed

### Implemented Features

- Cytoscape.js interactive network visualization.
- Case-specific graph retrieval through FastAPI.
- Distinct colors and shapes for six entity types.
- Entity labels, relationship labels and directional arrows.
- Interactive node selection and entity details.
- Connected-node and relationship highlighting.
- Relationship type filtering.
- Graph-based entity search.
- Automatic zoom and centering on selected entities.
- Graph zoom, pan and fit controls.
- Original node position restoration.
- Direct network exploration from case details.
- Direct network exploration after dataset upload.
- Loading, error, retry and empty-state handling.

### Verification Results

- Backend automated tests: 123 passed.
- Frontend ESLint: 0 errors and 0 warnings.
- Frontend production build: successful.
- End-to-end upload-to-graph workflow: successful.
- Dataset verification: 98 entities and 322 relationships.

### Known Limitations

- Large frontend JavaScript bundle; code splitting deferred.
- Graph layouts may differ between case loads.
- Graph search is limited to currently loaded entities.
- Advanced analytics and AI features are not yet implemented.
- Intended for local use with synthetic or anonymized datasets.
- Decision-support only; does not determine criminal guilt.

### Iteration 1 - Functional MVP

The complete dataset ingestion, validation, storage,
API retrieval and interactive visualization workflow
has been implemented and verified.


## Graph Analytics and Timeline (Phase 8)

### Shortest Path Analysis

- Directed and undirected shortest path analysis using NetworkX.
- Interactive source and destination entity selection.
- Visual highlighting of paths in the network graph.
- Support for parallel relationships.

### Centrality Analysis

- Degree centrality for identifying highly connected entities.
- Betweenness centrality for identifying intermediary entities.
- Ranked results with interactive entity selection.
- Centrality scores describe network structure, not criminal guilt.

### Financial Analysis

- Transaction filtering by currency and amount.
- Transaction summaries and currency-specific totals.
- Financial chain detection with configurable hop limits.
- Chronological, same-currency transaction chains.
- Interactive highlighting of financial chains.
- Transaction amounts represented in minor currency units.

Financial chains represent possible transaction connections,
not proof that the same funds moved through every account.

### Timeline Analysis

- Chronological exploration of case relationships.
- Support for point events and relationship periods.
- Date range and relationship type filtering.
- Interactive event details.
- Timeline-based graph filtering.
- Dynamic entity and relationship counts.
- Search restricted to visible entities.
- Graph reset functionality.

Other analytical tools are unavailable while timeline-based
graph filtering is active because they analyze the full case.

### Analytics API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | /path | Shortest path analysis |
| GET | /analytics/centrality | Centrality rankings |
| GET | /analytics/transactions | Financial transaction analysis |
| GET | /analytics/financial-chains | Financial chain detection |
| GET | /timeline | Timeline extraction and filtering |

All analytical features operate on synthetic case data and
are intended for exploratory decision support only.


## Advanced AI and NLP Features

### Community Detection
- Louvain community detection using NetworkX.
- Community membership, size and modularity.
- Interactive community highlighting.
- Communities represent structural groupings, not criminal associations.

### Anomaly Detection
- Statistical anomaly detection using Z-scores.
- Entity degree anomalies.
- Communication frequency anomalies.
- Transaction frequency and amount anomalies.
- Configurable detection threshold.
- Interactive anomaly highlighting.
- Statistical deviations do not establish criminal activity.

### NLP Information Extraction
- Named entity recognition using spaCy.
- English language model: en_core_web_sm.
- Rule-based relationship extraction.
- Source evidence for extracted relationships.
- Dedicated frontend extraction page.
- Maximum input length of 20,000 characters.
- Extracted information remains unverified.
- No automatic insertion into Neo4j.

### Additional API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /analytics/communities | Community detection |
| GET | /analytics/anomalies | Statistical anomaly detection |
| POST | /nlp/extract | Extract entities and relationships |

### Limitations

- NLP extraction may miss or incorrectly identify information.
- Rule-based extraction has limited contextual understanding.
- Anomaly detection identifies statistical deviations, not criminal intent.
- All features are intended for decision support using synthetic data.
- Human review is required.
