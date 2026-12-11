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


class TestCentrality(unittest.TestCase):

    def setUp(self):
        import networkx as nx

        self.graph = nx.MultiDiGraph()

        for node_id in ["A", "B", "C", "D", "E"]:
            self.graph.add_node(
                node_id,
                entity_type="Person",
                properties={}
            )

        for target in ["B", "C", "D", "E"]:
            self.graph.add_edge("A", target)

    def get_scores(self):
        from backend.app.services.analytics import calculate_centrality

        return {
            item["id"]: item
            for item in calculate_centrality(self.graph)
        }

    def test_degree_centrality(self):
        scores = self.get_scores()

        self.assertEqual(scores["A"]["degree"], 4)
        self.assertAlmostEqual(scores["A"]["degree_centrality"], 1.0)

        for node_id in ["B", "C", "D", "E"]:
            self.assertEqual(scores[node_id]["degree"], 1)
            self.assertAlmostEqual(
                scores[node_id]["degree_centrality"], 0.25
            )

    def test_betweenness_centrality(self):
        scores = self.get_scores()

        self.assertAlmostEqual(
            scores["A"]["betweenness_centrality"], 1.0
        )

        for node_id in ["B", "C", "D", "E"]:
            self.assertAlmostEqual(
                scores[node_id]["betweenness_centrality"], 0.0
            )

    def test_parallel_relationships(self):
        original = self.get_scores()
        self.graph.add_edge("A", "B")
        self.assertEqual(self.get_scores(), original)

    def test_reverse_relationships(self):
        original = self.get_scores()
        self.graph.add_edge("B", "A")
        self.assertEqual(self.get_scores(), original)

    def test_self_loops(self):
        original = self.get_scores()
        self.graph.add_edge("A", "A")
        self.assertEqual(self.get_scores(), original)

    def test_disconnected_entity(self):
        self.graph.add_node(
            "F",
            entity_type="Person",
            properties={}
        )

        scores = self.get_scores()

        self.assertEqual(scores["F"]["degree"], 0)
        self.assertEqual(scores["F"]["degree_centrality"], 0.0)
        self.assertEqual(scores["F"]["betweenness_centrality"], 0.0)

    def test_score_ranges(self):
        for item in self.get_scores().values():
            for metric in [
                "degree_centrality",
                "betweenness_centrality"
            ]:
                self.assertGreaterEqual(item[metric], 0)
                self.assertLessEqual(item[metric], 1)

    def test_empty_graph(self):
        from backend.app.services.analytics import calculate_centrality

        self.graph.clear()
        self.assertEqual(calculate_centrality(self.graph), [])
