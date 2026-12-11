import unittest
from datetime import datetime

from neo4j.time import DateTime

from backend.app.services.analytics import (
    build_networkx_graph,
    find_shortest_path
)
from backend.app.services.serialization import serialize_value


class TestAnalytics(unittest.TestCase):

    def setUp(self):
        self.graph_data = {
            "case_id": "test_case",
            "nodes": [
                {
                    "id": node_id,
                    "entity_type": "Person",
                    "properties": {}
                }
                for node_id in ["A", "B", "C", "D", "E"]
            ],
            "edges": [
                {
                    "id": edge_id,
                    "source": source,
                    "target": target,
                    "relationship_type": "CALLED",
                    "properties": {}
                }
                for source, target, edge_id in [
                    ("A", "B", "R001"),
                    ("A", "B", "R002"),
                    ("B", "C", "R003"),
                    ("C", "D", "R004"),
                    ("B", "D", "R005")
                ]
            ]
        }

        self.graph = build_networkx_graph(self.graph_data)

    def test_graph_conversion(self):
        self.assertEqual(self.graph.number_of_nodes(), 5)
        self.assertEqual(self.graph.number_of_edges(), 5)
        self.assertEqual(self.graph.graph["case_id"], "test_case")
        self.assertTrue(self.graph.is_directed())
        self.assertTrue(self.graph.is_multigraph())

    def test_parallel_relationships(self):
        self.assertEqual(
            self.graph.number_of_edges("A", "B"), 2
        )

    def test_invalid_relationship_endpoint(self):
        self.graph_data["edges"][0]["target"] = "INVALID"

        with self.assertRaises(ValueError):
            build_networkx_graph(self.graph_data)

    def test_shortest_path(self):
        result = find_shortest_path(self.graph, "A", "D")

        self.assertTrue(result["found"])
        self.assertEqual(result["nodes"], ["A", "B", "D"])
        self.assertEqual(result["path_length"], 2)

        self.assertEqual(
            {edge["id"] for edge in result["edges"]},
            {"R001", "R002", "R005"}
        )

    def test_directed_path(self):
        result = find_shortest_path(
            self.graph, "A", "D", directed=True
        )

        self.assertTrue(result["found"])
        self.assertEqual(result["path_length"], 2)

    def test_reverse_directed_path(self):
        result = find_shortest_path(
            self.graph, "D", "A", directed=True
        )

        self.assertFalse(result["found"])

    def test_undirected_path(self):
        result = find_shortest_path(self.graph, "D", "A")

        self.assertTrue(result["found"])
        self.assertEqual(result["path_length"], 2)

    def test_disconnected_entity(self):
        result = find_shortest_path(self.graph, "A", "E")

        self.assertFalse(result["found"])
        self.assertIsNone(result["path_length"])
        self.assertEqual(result["nodes"], [])
        self.assertEqual(result["edges"], [])

    def test_same_entity(self):
        result = find_shortest_path(self.graph, "A", "A")

        self.assertTrue(result["found"])
        self.assertEqual(result["path_length"], 0)
        self.assertEqual(result["nodes"], ["A"])
        self.assertEqual(result["edges"], [])

    def test_invalid_source(self):
        with self.assertRaises(ValueError):
            find_shortest_path(self.graph, "INVALID", "A")

    def test_invalid_target(self):
        with self.assertRaises(ValueError):
            find_shortest_path(self.graph, "A", "INVALID")


class TestSerialization(unittest.TestCase):

    def test_neo4j_datetime(self):
        value = DateTime(2026, 1, 2, 10, 0, 0)

        self.assertEqual(
            serialize_value(value),
            value.iso_format()
        )

    def test_python_datetime(self):
        value = datetime(2026, 1, 2, 10, 0, 0)

        self.assertEqual(
            serialize_value(value),
            "2026-01-02T10:00:00"
        )

    def test_nested_serialization(self):
        value = {
            "events": [
                {
                    "timestamp": datetime(2026, 1, 2),
                    "amount": 5000
                }
            ]
        }

        self.assertEqual(
            serialize_value(value),
            {
                "events": [
                    {
                        "timestamp": "2026-01-02T00:00:00",
                        "amount": 5000
                    }
                ]
            }
        )

    def test_ordinary_values(self):
        value = {
            "name": "Person A",
            "age": 42,
            "active": True,
            "optional": None
        }

        self.assertEqual(serialize_value(value), value)


if __name__ == "__main__":
    unittest.main()
