import unittest
import networkx as nx

from backend.app.services.community import detect_communities


class TestCommunityDetection(unittest.TestCase):

    def create_graph(self, nodes, edges):
        graph = nx.MultiDiGraph()

        for node in nodes:
            graph.add_node(
                node,
                entity_type="Person",
                properties={"name": node}
            )

        graph.add_edges_from(edges)
        return graph

    def test_empty_graph(self):
        graph = self.create_graph([], [])
        result = detect_communities(graph)

        self.assertEqual(result["total_communities"], 0)
        self.assertEqual(result["total_entities"], 0)
        self.assertIsNone(result["modularity"])

    def test_isolated_nodes(self):
        graph = self.create_graph("ABC", [])
        result = detect_communities(graph)

        self.assertEqual(result["total_communities"], 3)
        self.assertEqual(result["total_entities"], 3)

    def test_separate_communities(self):
        graph = self.create_graph(
            "ABCDEF",
            [
                ("A", "B"), ("B", "C"), ("C", "A"),
                ("D", "E"), ("E", "F"), ("F", "D")
            ]
        )

        result = detect_communities(graph)

        self.assertEqual(result["total_communities"], 2)

        for community in result["communities"]:
            self.assertEqual(community["size"], 3)

    def test_parallel_edges_and_self_loops(self):
        graph = self.create_graph(
            "AB",
            [
                ("A", "B"),
                ("A", "B"),
                ("B", "A"),
                ("A", "A")
            ]
        )

        result = detect_communities(graph)

        self.assertEqual(result["total_communities"], 1)
        self.assertEqual(
            result["communities"][0]["internal_connections"],
            1
        )

    def test_reproducibility(self):
        graph = self.create_graph(
            "ABCD",
            [("A", "B"), ("B", "C"), ("C", "D")]
        )

        self.assertEqual(
            detect_communities(graph),
            detect_communities(graph)
        )


if __name__ == "__main__":
    unittest.main()
