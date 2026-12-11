import unittest

from fastapi.testclient import TestClient
from backend.app.main import app

from io import BytesIO

from unittest.mock import patch
from neo4j.exceptions import ServiceUnavailable

from pathlib import Path
from zipfile import ZipFile
from uuid import uuid4

import os

@unittest.skipUnless(
    os.getenv("RUN_NEO4J_TESTS") == "1",
    "Neo4j API integration tests are disabled"
)
class TestAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def test_root(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")

    def test_health(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")
        self.assertEqual(response.json()["database"], "connected")

    def test_cases(self):
        response = self.client.get("/cases")

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertIn("total_cases", data)
        self.assertIn("cases", data)

        case_ids = [case["case_id"] for case in data["cases"]]

        self.assertIn("case_001", case_ids)

    def test_case_details(self):
        response = self.client.get("/cases/case_001")

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["case_id"], "case_001")
        self.assertEqual(data["total_nodes"], 98)
        self.assertEqual(data["entity_counts"]["Person"], 25)
        self.assertEqual(data["entity_counts"]["BankAccount"], 15)

    def test_case_not_found(self):
        response = self.client.get("/cases/case_999999999")

        self.assertEqual(response.status_code, 404)

    def test_entities(self):
        response = self.client.get(
            "/entities",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_entities"], 98)

    def test_entity_type_filter(self):
        response = self.client.get(
            "/entities",
            params={
                "case_id": "case_001",
                "entity_type": "Person"
            }
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["total_entities"], 25)

        for entity in data["entities"]:
            self.assertEqual(entity["entity_type"], "Person")

    def test_entity_search(self):
        response = self.client.get(
            "/entities",
            params={
                "case_id": "case_001",
                "search": "Arun Mehta"
            }
        )

        self.assertEqual(response.status_code, 200)

        entity_ids = [
            entity["id"]
            for entity in response.json()["entities"]
        ]

        self.assertIn("P001", entity_ids)

    def test_entity_details(self):
        response = self.client.get(
            "/entities/P001",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["id"], "P001")
        self.assertEqual(data["entity_type"], "Person")
        self.assertEqual(data["properties"]["name"], "Arun Mehta")

    def test_entity_not_found(self):
        response = self.client.get(
            "/entities/XYZ999",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 404)

    def test_entity_connections(self):
        response = self.client.get(
            "/entities/P001/connections",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["entity_id"], "P001")
        self.assertEqual(data["total_connections"], 9)
        self.assertEqual(len(data["connections"]), 9)

    def test_graph(self):
        response = self.client.get(
            "/graph",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["total_nodes"], 98)
        self.assertEqual(data["total_edges"], 322)
        self.assertEqual(len(data["nodes"]), 98)
        self.assertEqual(len(data["edges"]), 322)

    def test_graph_relationship_filter(self):
        response = self.client.get(
            "/graph",
            params={
                "case_id": "case_001",
                "relationship_type": "CALLED"
            }
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["total_nodes"], 98)
        self.assertEqual(data["total_edges"], 80)

        for edge in data["edges"]:
            self.assertEqual(edge["relationship_type"], "CALLED")

    def test_graph_invalid_case(self):
        response = self.client.get(
            "/graph",
            params={"case_id": "case_999999999"}
        )

        self.assertEqual(response.status_code, 404)

    def test_graph_edge_integrity(self):
        response = self.client.get(
            "/graph",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        node_ids = {node["id"] for node in data["nodes"]}

        for edge in data["edges"]:
            self.assertIn(edge["source"], node_ids)
            self.assertIn(edge["target"], node_ids)


    def test_shortest_path(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "P001",
                "target": "P002"
            }
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertTrue(data["found"])
        self.assertEqual(data["path_length"], 1)
        self.assertEqual(data["nodes"], ["P001", "P002"])
        self.assertFalse(data["directed"])

        edge_ids = {edge["id"] for edge in data["edges"]}
        self.assertIn("M001", edge_ids)

    def test_shortest_path_directed(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "P001",
                "target": "P002",
                "directed": True
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["directed"])
        self.assertTrue(response.json()["found"])
        self.assertEqual(response.json()["path_length"], 1)

    def test_shortest_path_same_entity(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "P001",
                "target": "P001"
            }
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertTrue(data["found"])
        self.assertEqual(data["path_length"], 0)
        self.assertEqual(data["nodes"], ["P001"])
        self.assertEqual(data["edges"], [])

    def test_shortest_path_invalid_case(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_999999999",
                "source": "P001",
                "target": "P002"
            }
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "Case not found"
        )

    def test_shortest_path_invalid_source(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "INVALID",
                "target": "P002"
            }
        )

        self.assertEqual(response.status_code, 404)

    def test_shortest_path_invalid_target(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "P001",
                "target": "INVALID"
            }
        )

        self.assertEqual(response.status_code, 404)

    def test_shortest_path_missing_parameter(self):
        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "P001"
            }
        )

        self.assertEqual(response.status_code, 422)

    def test_shortest_path_timestamp_serialization(self):
        from datetime import datetime

        response = self.client.get(
            "/path",
            params={
                "case_id": "case_001",
                "source": "P001",
                "target": "P002"
            }
        )

        self.assertEqual(response.status_code, 200)

        edge = next(
            edge for edge in response.json()["edges"]
            if edge["id"] == "M001"
        )

        timestamp = edge["properties"]["timestamp"]

        self.assertIsInstance(timestamp, str)

        parsed = datetime.fromisoformat(timestamp)

        self.assertEqual(parsed.year, 2026)
        self.assertIsNotNone(parsed.utcoffset())



    def test_centrality_degree(self):
        response = self.client.get(
            "/analytics/centrality",
            params={
                "case_id": "case_001",
                "metric": "degree",
                "limit": 5
            }
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["total_entities"], 98)
        self.assertEqual(data["returned_entities"], 5)
        self.assertEqual(len(data["results"]), 5)

        scores = [
            item["degree_centrality"]
            for item in data["results"]
        ]

        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_centrality_betweenness(self):
        response = self.client.get(
            "/analytics/centrality",
            params={
                "case_id": "case_001",
                "metric": "betweenness",
                "limit": 5
            }
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        scores = [
            item["betweenness_centrality"]
            for item in data["results"]
        ]

        self.assertEqual(len(scores), 5)
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_centrality_default_parameters(self):
        response = self.client.get(
            "/analytics/centrality",
            params={"case_id": "case_001"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["metric"], "degree")
        self.assertEqual(data["returned_entities"], 10)

    def test_centrality_ranks(self):
        response = self.client.get(
            "/analytics/centrality",
            params={"case_id": "case_001", "limit": 5}
        )

        self.assertEqual(response.status_code, 200)

        ranks = [
            item["rank"]
            for item in response.json()["results"]
        ]

        self.assertEqual(ranks, [1, 2, 3, 4, 5])

    def test_centrality_invalid_case(self):
        response = self.client.get(
            "/analytics/centrality",
            params={"case_id": "case_999"}
        )

        self.assertEqual(response.status_code, 404)

    def test_centrality_invalid_metric(self):
        response = self.client.get(
            "/analytics/centrality",
            params={
                "case_id": "case_001",
                "metric": "invalid"
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_centrality_invalid_limit(self):
        for limit in [-1, 0, 101]:
            with self.subTest(limit=limit):
                response = self.client.get(
                    "/analytics/centrality",
                    params={
                        "case_id": "case_001",
                        "limit": limit
                    }
                )

                self.assertEqual(response.status_code, 400)

    def test_centrality_missing_case_id(self):
        response = self.client.get("/analytics/centrality")

        self.assertEqual(response.status_code, 422)


    def test_financial_transactions(self):
        response = self.client.get(
            "/analytics/transactions",
            params={"case_id": "case_001"}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["summary"]["total_transactions"], 75)
        self.assertEqual(len(data["transactions"]), 75)

    def test_financial_amount_filter(self):
        response = self.client.get(
            "/analytics/transactions",
            params={
                "case_id": "case_001",
                "min_amount_minor": 10000000,
                "currency": "INR"
            }
        )
        self.assertEqual(response.status_code, 200)

        transactions = response.json()["transactions"]
        self.assertGreater(len(transactions), 0)

        for transaction in transactions:
            properties = transaction["properties"]
            self.assertGreaterEqual(
                properties["amount_minor"], 10000000
            )
            self.assertEqual(properties["currency"], "INR")

    def test_financial_invalid_range(self):
        response = self.client.get(
            "/analytics/transactions",
            params={
                "case_id": "case_001",
                "min_amount_minor": 1000,
                "max_amount_minor": 500,
                "currency": "INR"
            }
        )
        self.assertEqual(response.status_code, 400)

    def test_financial_missing_currency(self):
        response = self.client.get(
            "/analytics/transactions",
            params={
                "case_id": "case_001",
                "min_amount_minor": 1000
            }
        )
        self.assertEqual(response.status_code, 400)

    def test_financial_invalid_case(self):
        response = self.client.get(
            "/analytics/transactions",
            params={"case_id": "case_999"}
        )
        self.assertEqual(response.status_code, 404)

    def test_financial_chains(self):
        response = self.client.get(
            "/analytics/financial-chains",
            params={
                "case_id": "case_001",
                "source": "ACC001",
                "target": "ACC014",
                "limit": 5,
                "currency": "INR"
            }
        )
        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertGreater(data["total_chains"], 0)
        self.assertLessEqual(data["total_chains"], 5)

        for chain in data["chains"]:
            self.assertEqual(chain["nodes"][0], "ACC001")
            self.assertEqual(chain["nodes"][-1], "ACC014")
            self.assertEqual(chain["currency"], "INR")
            self.assertLessEqual(chain["path_length"], 4)

    def test_financial_chain_invalid_source(self):
        response = self.client.get(
            "/analytics/financial-chains",
            params={
                "case_id": "case_001",
                "source": "P001",
                "target": "ACC014"
            }
        )
        self.assertEqual(response.status_code, 404)

    def test_financial_chain_invalid_target(self):
        response = self.client.get(
            "/analytics/financial-chains",
            params={
                "case_id": "case_001",
                "source": "ACC001",
                "target": "P001"
            }
        )
        self.assertEqual(response.status_code, 404)

    def test_financial_chain_invalid_hops(self):
        response = self.client.get(
            "/analytics/financial-chains",
            params={
                "case_id": "case_001",
                "source": "ACC001",
                "target": "ACC014",
                "max_hops": 7
            }
        )
        self.assertEqual(response.status_code, 400)

    def test_financial_chain_same_account(self):
        response = self.client.get(
            "/analytics/financial-chains",
            params={
                "case_id": "case_001",
                "source": "ACC001",
                "target": "ACC001"
            }
        )
        self.assertEqual(response.status_code, 400)


    def test_timeline_all_events(self):
        response = self.client.get(
            "/timeline",
            params={"case_id": "case_001"}
        )
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_events"], 322)
        self.assertEqual(data["returned_events"], 322)
        self.assertEqual(len(data["events"]), 322)

    def test_timeline_relationship_filter(self):
        response = self.client.get(
            "/timeline",
            params={
                "case_id": "case_001",
                "relationship_type": "CALLED"
            }
        )
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["returned_events"], 80)

        for event in data["events"]:
            self.assertEqual(event["relationship_type"], "CALLED")

    def test_timeline_date_range(self):
        response = self.client.get(
            "/timeline",
            params={
                "case_id": "case_001",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
                "relationship_type": "CALLED"
            }
        )
        self.assertEqual(response.status_code, 200)

        events = response.json()["events"]
        self.assertGreater(len(events), 0)

        for event in events:
            event_date = event["start"][:10]
            self.assertGreaterEqual(event_date, "2026-01-01")
            self.assertLessEqual(event_date, "2026-01-10")

    def test_timeline_chronological_order(self):
        from backend.app.services.timeline import temporal_sort_key

        response = self.client.get(
            "/timeline",
            params={"case_id": "case_001"}
        )
        self.assertEqual(response.status_code, 200)

        events = response.json()["events"]
        keys = [
            (temporal_sort_key(event["start"]), event["id"])
            for event in events
        ]

        self.assertEqual(keys, sorted(keys))

    def test_timeline_period_relationships(self):
        response = self.client.get(
            "/timeline",
            params={
                "case_id": "case_001",
                "relationship_type": "WORKS_FOR"
            }
        )
        self.assertEqual(response.status_code, 200)

        events = response.json()["events"]
        self.assertEqual(len(events), 20)

        for event in events:
            self.assertEqual(event["event_type"], "period")

    def test_timeline_invalid_date_range(self):
        response = self.client.get(
            "/timeline",
            params={
                "case_id": "case_001",
                "start_date": "2026-01-20",
                "end_date": "2026-01-10"
            }
        )
        self.assertEqual(response.status_code, 400)

    def test_timeline_invalid_date_format(self):
        response = self.client.get(
            "/timeline",
            params={
                "case_id": "case_001",
                "start_date": "invalid"
            }
        )
        self.assertEqual(response.status_code, 400)

    def test_timeline_invalid_relationship_type(self):
        response = self.client.get(
            "/timeline",
            params={
                "case_id": "case_001",
                "relationship_type": "INVALID"
            }
        )
        self.assertEqual(response.status_code, 400)

    def test_timeline_invalid_case(self):
        response = self.client.get(
            "/timeline",
            params={"case_id": "case_999"}
        )
        self.assertEqual(response.status_code, 404)

    def test_timeline_missing_case(self):
        response = self.client.get("/timeline")
        self.assertEqual(response.status_code, 422)

    def test_upload_invalid_case_id(self):
        response = self.client.post(
            "/upload",
            data={"case_id": "hello"},
            files={
                "file": (
                    "dataset.zip",
                    BytesIO(b"test"),
                    "application/zip"
                )
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Invalid case ID format."
        )

    def test_upload_invalid_file_type(self):
        response = self.client.post(
            "/upload",
            data={"case_id": "case_999999998"},
            files={
                "file": (
                    "persons.csv",
                    BytesIO(b"id,name"),
                    "text/csv"
                )
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_upload_invalid_zip(self):
        response = self.client.post(
            "/upload",
            data={"case_id": "case_999999998"},
            files={
                "file": (
                    "fake.zip",
                    BytesIO(b"This is not a ZIP file."),
                    "application/zip"
                )
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_upload_duplicate_case(self):
        response = self.client.post(
            "/upload",
            data={"case_id": "case_001"},
            files={
                "file": (
                    "dataset.zip",
                    BytesIO(b"test"),
                    "application/zip"
                )
            }
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            response.json()["detail"],
            "Case ID already exists."
        )

    def test_upload_missing_file(self):
        response = self.client.post(
            "/upload",
            data={"case_id": "case_999999998"}
        )

        self.assertEqual(response.status_code, 422)

    def test_cors_allowed_origin(self):
        allowed_origins = [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173"
        ]

        for origin in allowed_origins:
            with self.subTest(origin=origin):
                response = self.client.get(
                    "/",
                    headers={"Origin": origin}
                )

                self.assertEqual(response.status_code, 200)

                self.assertEqual(
                    response.headers["access-control-allow-origin"],
                    origin
                )

    def test_cors_disallowed_origin(self):
        response = self.client.get(
            "/",
            headers={
                "Origin": "http://unknown-site.example"
            }
        )

        self.assertNotIn(
            "access-control-allow-origin",
            response.headers
        )

    def test_database_unavailable(self):
        with patch.object(
            app.state.driver,
            "execute_query",
            side_effect=ServiceUnavailable("Simulated failure")
        ):
            response = self.client.get("/cases")

        self.assertEqual(response.status_code, 503)

        self.assertEqual(
            response.json()["detail"],
            "Database is temporarily unavailable."
        )

    def test_upload_valid_dataset(self):
        case_id = f"case_{uuid4().int % 900000000 + 100000000}"

        dataset_path = Path("data/case_001")
        zip_buffer = BytesIO()

        with ZipFile(zip_buffer, "w") as archive:
            for csv_file in dataset_path.rglob("*.csv"):
                archive.write(
                    csv_file,
                    csv_file.relative_to(dataset_path)
                )

        zip_buffer.seek(0)

        driver = app.state.driver
        database = app.state.database

        existing = self.client.get(f"/cases/{case_id}")
        self.assertEqual(existing.status_code, 404)

        try:
            response = self.client.post(
                "/upload",
                data={"case_id": case_id},
                files={
                    "file": (
                        "dataset.zip",
                        zip_buffer,
                        "application/zip"
                    )
                }
            )

            self.assertEqual(response.status_code, 201)

            data = response.json()

            self.assertTrue(data["success"])
            self.assertEqual(data["case_id"], case_id)

            summary = data["import_summary"]

            self.assertEqual(summary["total_nodes"], 98)
            self.assertEqual(summary["total_relationships"], 322)

            graph_response = self.client.get(
                "/graph",
                params={"case_id": case_id}
            )

            self.assertEqual(graph_response.status_code, 200)
            self.assertEqual(graph_response.json()["total_nodes"], 98)
            self.assertEqual(graph_response.json()["total_edges"], 322)

        finally:
            driver.execute_query(
                """
                MATCH (n {case_id: $case_id})
                DETACH DELETE n
                """,
                case_id=case_id,
                database_=database
            )

    def test_upload_invalid_dataset(self):
        case_id = f"case_{uuid4().int % 900000000 + 100000000}"

        dataset_path = Path("data/case_001")
        zip_buffer = BytesIO()

        with ZipFile(zip_buffer, "w") as archive:
            for csv_file in dataset_path.rglob("*.csv"):

                relative_path = csv_file.relative_to(dataset_path)

                if relative_path.as_posix() == "nodes/persons.csv":
                    content = csv_file.read_text(encoding="utf-8")
                    content = content.replace(",42,", ",-10,", 1)

                    archive.writestr(
                        relative_path.as_posix(),
                        content
                    )

                else:
                    archive.write(csv_file, relative_path)

        zip_buffer.seek(0)

        driver = app.state.driver
        database = app.state.database

        existing = self.client.get(f"/cases/{case_id}")
        self.assertEqual(existing.status_code, 404)

        try:
            response = self.client.post(
                "/upload",
                data={"case_id": case_id},
                files={
                    "file": (
                        "invalid_dataset.zip",
                        zip_buffer,
                        "application/zip"
                    )
                }
            )

            self.assertEqual(response.status_code, 422)

            case_response = self.client.get(f"/cases/{case_id}")

            self.assertEqual(case_response.status_code, 404)

        finally:
            driver.execute_query(
                """
                MATCH (n {case_id: $case_id})
                DETACH DELETE n
                """,
                case_id=case_id,
                database_=database
            )

if __name__ == "__main__":
    unittest.main()
