from backend.app.services.timeline import extract_timeline, filter_timeline
from backend.app.services.financial import filter_transactions, summarize_transactions, find_transaction_chains
from backend.app.services.analytics import build_networkx_graph, find_shortest_path, calculate_centrality
from backend.app.services.graph import retrieve_graph
import re
from threading import Lock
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
    graph = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id,
        relationship_type
    )

    if graph is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    return graph



@app.get("/path")
def get_shortest_path(
    request: Request,
    case_id: str,
    source: str,
    target: str,
    directed: bool = False
):
    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    graph = build_networkx_graph(graph_data)

    try:
        result = find_shortest_path(
            graph, source, target, directed
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    return {
        "case_id": case_id,
        "source": source,
        "target": target,
        **result
    }



@app.get("/analytics/centrality")
def get_centrality(
    request: Request,
    case_id: str,
    metric: str = "degree",
    limit: int = 10
):
    metrics = {
        "degree": "degree_centrality",
        "betweenness": "betweenness_centrality"
    }

    if metric not in metrics:
        raise HTTPException(
            status_code=400,
            detail="Invalid centrality metric"
        )

    if not 1 <= limit <= 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100"
        )

    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    graph = build_networkx_graph(graph_data)
    results = calculate_centrality(graph)

    ranked = sorted(
        results,
        key=lambda item: (-item[metrics[metric]], item["id"])
    )

    ranked = ranked[:limit]

    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank

    return {
        "case_id": case_id,
        "metric": metric,
        "total_entities": graph.number_of_nodes(),
        "returned_entities": len(ranked),
        "results": ranked
    }



@app.get("/analytics/transactions")
def get_financial_transactions(
    request: Request,
    case_id: str,
    min_amount_minor: int | None = None,
    max_amount_minor: int | None = None,
    currency: str | None = None
):
    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id,
        "TRANSFERRED"
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    try:
        transactions = filter_transactions(
            graph_data,
            min_amount_minor=min_amount_minor,
            max_amount_minor=max_amount_minor,
            currency=currency
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    return {
        "case_id": case_id,
        "filters": {
            "min_amount_minor": min_amount_minor,
            "max_amount_minor": max_amount_minor,
            "currency": currency
        },
        "summary": summarize_transactions(transactions),
        "transactions": transactions
    }



@app.get("/analytics/financial-chains")
def get_financial_chains(
    request: Request,
    case_id: str,
    source: str,
    target: str,
    max_hops: int = 4,
    limit: int = 20,
    currency: str | None = None,
    min_amount_minor: int | None = None
):
    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id,
        "TRANSFERRED"
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    accounts = {
        node["id"]
        for node in graph_data["nodes"]
        if node["entity_type"] == "BankAccount"
    }

    if source not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Source bank account not found"
        )

    if target not in accounts:
        raise HTTPException(
            status_code=404,
            detail="Target bank account not found"
        )

    try:
        transactions = filter_transactions(
            graph_data,
            min_amount_minor=min_amount_minor,
            currency=currency
        )

        chains = find_transaction_chains(
            transactions,
            source,
            target,
            max_hops=max_hops,
            limit=limit
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    return {
        "case_id": case_id,
        "source": source,
        "target": target,
        "max_hops": max_hops,
        "limit": limit,
        "total_chains": len(chains),
        "chains": chains
    }



@app.get("/timeline")
def get_timeline(
    request: Request,
    case_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    relationship_type: str | None = None
):
    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    valid_types = {
        "CALLED",
        "TRANSFERRED",
        "MET",
        "OWNS",
        "WORKS_FOR",
        "TRAVELED_TO",
        "LOCATED_AT",
        "ASSOCIATED_WITH"
    }

    if relationship_type and relationship_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid relationship type"
        )

    events = extract_timeline(graph_data)

    try:
        filtered = filter_timeline(
            events,
            start_date=start_date,
            end_date=end_date,
            relationship_type=relationship_type
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    return {
        "case_id": case_id,
        "filters": {
            "start_date": start_date,
            "end_date": end_date,
            "relationship_type": relationship_type
        },
        "total_events": len(events),
        "returned_events": len(filtered),
        "events": filtered
    }


upload_lock = Lock()


@app.post("/upload", status_code=201)
def upload_dataset(
    request: Request,
    case_id: str = Form(...),
    file: UploadFile = File(...)
):
    with upload_lock:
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


@app.get("/analytics/communities")
def get_communities(
    request: Request,
    case_id: str
):
    from backend.app.services.community import detect_communities

    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    graph = build_networkx_graph(graph_data)
    result = detect_communities(graph)

    return {
        "case_id": case_id,
        **result
    }


@app.get("/analytics/anomalies")
def get_anomalies(
    request: Request,
    case_id: str,
    threshold: float = 2.5
):
    from math import isfinite
    from backend.app.services.anomaly import detect_anomalies

    if not isfinite(threshold) or threshold <= 0:
        raise HTTPException(
            status_code=400,
            detail="Threshold must be positive and finite"
        )

    graph_data = retrieve_graph(
        request.app.state.driver,
        request.app.state.database,
        case_id
    )

    if graph_data is None:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    graph = build_networkx_graph(graph_data)
    result = detect_anomalies(graph, threshold)

    return {
        "case_id": case_id,
        **result
    }


from pydantic import BaseModel, Field


class NLPRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


@app.post("/nlp/extract")
def extract_information(payload: NLPRequest):
    from backend.app.services.nlp import analyze_text

    try:
        return analyze_text(payload.text)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
