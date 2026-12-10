import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from fastapi import UploadFile, File, Form

from neo4j.exceptions import ServiceUnavailable, SessionExpired

from fastapi.responses import JSONResponse

from backend.app.services.upload import (
    extract_dataset,
    MAX_UPLOAD_SIZE
)

from backend.app.database.importer import import_case

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException

from backend.app.database.connection import (
    get_driver,
    get_database_name
)

from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    driver = get_driver()

    try:
        driver.verify_connectivity()

        app.state.driver = driver
        app.state.database = get_database_name()

        print("Neo4j connection established!")

        yield

    finally:
        driver.close()
        print("Neo4j driver closed!")


app = FastAPI(
    title="AI-Powered Criminal Network Analysis System",
    description="Backend API for synthetic investigation network analysis",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)

@app.exception_handler(ServiceUnavailable)
@app.exception_handler(SessionExpired)
async def database_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database is temporarily unavailable."
        }
    )


@app.get("/")
def root():
    return {
        "message": "Criminal Network Analysis API is running",
        "status": "success"
    }

@app.get("/health")
def health_check(request: Request):
    driver = request.app.state.driver
    database = request.app.state.database

    try:
        records, _, _ = driver.execute_query(
            "RETURN 1 AS result",
            database_=database
        )

        return {
            "status": "healthy",
            "database": "connected",
            "database_name": database
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

@app.get("/cases")
def get_cases(request: Request):
    driver = request.app.state.driver
    database = request.app.state.database

    records, _, _ = driver.execute_query(
        """
        MATCH (n)
        WHERE n.case_id IS NOT NULL
        WITH n.case_id AS case_id, count(n) AS node_count

        OPTIONAL MATCH (a)-[r]->(b)
        WHERE r.case_id = case_id
          AND a.case_id = case_id
          AND b.case_id = case_id

        RETURN case_id,
               node_count,
               count(r) AS relationship_count
        ORDER BY case_id
        """,
        database_=database
    )

    return {
        "total_cases": len(records),
        "cases": [record.data() for record in records]
    }

@app.get("/cases/{case_id}")
def get_case(case_id: str, request: Request):
    driver = request.app.state.driver
    database = request.app.state.database

    records, _, _ = driver.execute_query(
        """
        MATCH (n {case_id: $case_id})
        RETURN labels(n)[0] AS entity_type,
               count(n) AS count
        ORDER BY entity_type
        """,
        case_id=case_id,
        database_=database
    )

    if not records:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    return {
        "case_id": case_id,
        "total_nodes": sum(record["count"] for record in records),
        "entity_counts": {
            record["entity_type"]: record["count"]
            for record in records
        }
    }

@app.get("/entities")
def get_entities(
    request: Request,
    case_id: str,
    entity_type: str | None = None,
    search: str | None = None
):
    driver = request.app.state.driver
    database = request.app.state.database

    records, _, _ = driver.execute_query(
        """
        MATCH (n {case_id: $case_id})

        WHERE ($entity_type IS NULL
               OR $entity_type IN labels(n))

          AND ($search IS NULL
               OR any(
                   key IN keys(n)
                   WHERE key <> 'case_id'
                   AND toLower(toString(n[key]))
                       CONTAINS toLower($search)
               ))

        RETURN n.id AS id,
               labels(n)[0] AS entity_type,
               properties(n) AS properties
        ORDER BY entity_type, id
        """,
        case_id=case_id,
        entity_type=entity_type,
        search=search,
        database_=database
    )

    return {
        "case_id": case_id,
        "total_entities": len(records),
        "entities": [record.data() for record in records]
    }

@app.get("/entities/{entity_id}")
def get_entity(
    entity_id: str,
    request: Request,
    case_id: str
):
    driver = request.app.state.driver
    database = request.app.state.database

    records, _, _ = driver.execute_query(
        """
        MATCH (n {
            case_id: $case_id,
            id: $entity_id
        })

        RETURN n.id AS id,
               labels(n)[0] AS entity_type,
               properties(n) AS properties
        """,
        case_id=case_id,
        entity_id=entity_id,
        database_=database
    )

    if not records:
        raise HTTPException(
            status_code=404,
            detail="Entity not found"
        )

    return records[0].data()

@app.get("/entities/{entity_id}/connections")
def get_entity_connections(
    entity_id: str,
    request: Request,
    case_id: str
):
    driver = request.app.state.driver
    database = request.app.state.database

    records, _, _ = driver.execute_query(
        """
        MATCH (n {
            case_id: $case_id,
            id: $entity_id
        })

        OPTIONAL MATCH (n)-[r]-(m)
        WHERE r.case_id = $case_id
          AND m.case_id = $case_id

        RETURN n.id AS entity_id,
               r.id AS relationship_id,
               type(r) AS relationship_type,
               startNode(r).id AS source,
               endNode(r).id AS target,
               properties(r) AS relationship_properties,
               m.id AS connected_entity_id,
               labels(m)[0] AS connected_entity_type,
               properties(m) AS connected_entity_properties

        ORDER BY relationship_type, relationship_id
        """,
        case_id=case_id,
        entity_id=entity_id,
        database_=database
    )

    if not records:
        raise HTTPException(
            status_code=404,
            detail="Entity not found"
        )

    connections = [
        record.data()
        for record in records
        if record["relationship_id"] is not None
    ]

    return {
        "case_id": case_id,
        "entity_id": entity_id,
        "total_connections": len(connections),
        "connections": connections
    }

@app.get("/graph")
def get_graph(
    request: Request,
    case_id: str,
    relationship_type: str | None = None
):
    driver = request.app.state.driver
    database = request.app.state.database

    node_records, _, _ = driver.execute_query(
        """
        MATCH (n {case_id: $case_id})

        RETURN n.id AS id,
               labels(n)[0] AS entity_type,
               properties(n) AS properties

        ORDER BY id
        """,
        case_id=case_id,
        database_=database
    )

    if not node_records:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    edge_records, _, _ = driver.execute_query(
        """
        MATCH (a)-[r]->(b)

        WHERE a.case_id = $case_id
                AND b.case_id = $case_id
                AND r.case_id = $case_id
                AND ($relationship_type IS NULL
                    OR type(r) = $relationship_type)

        RETURN r.id AS id,
               a.id AS source,
               b.id AS target,
               type(r) AS relationship_type,
               properties(r) AS properties

        ORDER BY id
        """,
        case_id=case_id,
        relationship_type=relationship_type,
        database_=database
    )

    nodes = [record.data() for record in node_records]
    edges = [record.data() for record in edge_records]

    return {
        "case_id": case_id,
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "nodes": nodes,
        "edges": edges
    }

@app.post("/upload", status_code=201)
def upload_dataset(
    request: Request,
    case_id: str = Form(...),
    file: UploadFile = File(...)
):
    if not re.fullmatch(r"case_[0-9]{3,9}", case_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid case ID format."
        )

    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Only ZIP files are accepted."
        )

    driver = request.app.state.driver
    database = request.app.state.database

    records, _, _ = driver.execute_query(
        """
        MATCH (n {case_id: $case_id})
        RETURN count(n) AS node_count
        """,
        case_id=case_id,
        database_=database
    )

    if records[0]["node_count"] > 0:
        raise HTTPException(
            status_code=409,
            detail="Case ID already exists."
        )

    with TemporaryDirectory() as temp_dir:

        temp_path = Path(temp_dir)
        zip_path = temp_path / "dataset.zip"
        case_path = temp_path / case_id

        content = file.file.read(MAX_UPLOAD_SIZE + 1)

        if len(content) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Upload exceeds 10 MB limit."
            )

        zip_path.write_bytes(content)

        try:
            extract_dataset(zip_path, case_path)

        except (ValueError, BadZipFile, OSError, RuntimeError) as error:
            raise HTTPException(
                status_code=400,
                detail="Invalid or unsafe ZIP dataset."
            ) from error

        result = import_case(case_path)

        if not result["success"]:
            raise HTTPException(
                status_code=422,
                detail=result["report"]
            )

        return {
            "success": True,
            "case_id": case_id,
            "import_summary": result["import_summary"]
        }
