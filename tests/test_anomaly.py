import unittest
import networkx as nx

from backend.app.services.anomaly import (
    detect_high_outliers,
    detect_anomalies
)


class TestAnomalyDetection(unittest.TestCase):

    def test_high_outlier(self):
        values = {str(i): 5 for i in range(9)}
        values["outlier"] = 100

        result = detect_high_outliers(values)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], "outlier")

    def test_identical_values(self):
        values = {str(i): 10 for i in range(10)}
        self.assertEqual(detect_high_outliers(values), [])

    def test_small_sample(self):
        self.assertEqual(
            detect_high_outliers({"A": 1, "B": 100}),
            []
        )

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            detect_high_outliers({}, -1)

    def test_empty_graph(self):
        result = detect_anomalies(nx.MultiDiGraph())
        self.assertEqual(result["total_anomalies"], 0)

    def test_degree_anomaly(self):
        graph = nx.MultiDiGraph()

        for i in range(10):
            graph.add_node(
                f"P{i}",
                entity_type="Person",
                properties={}
            )

        for i in range(1, 10):
            graph.add_edge(
                "P0", f"P{i}",
                relationship_type="MET"
            )

        result = detect_anomalies(graph)

        self.assertEqual(result["anomaly_counts"]["degree"], 1)

    def test_communication_anomaly(self):
        graph = nx.MultiDiGraph()

        for i in range(10):
            graph.add_node(
                f"PH{i}",
                entity_type="PhoneNumber",
                properties={}
            )

        for i in range(1, 10):
            for _ in range(5):
                graph.add_edge(
                    "PH0", f"PH{i}",
                    relationship_type="CALLED"
                )

        result = detect_anomalies(graph)

        self.assertEqual(
            result["anomaly_counts"]["communication_frequency"],
            1
        )

    def test_financial_anomalies(self):
        graph = nx.MultiDiGraph()

        for i in range(10):
            graph.add_node(
                f"ACC{i}",
                entity_type="BankAccount",
                properties={}
            )

        for i in range(1, 10):
            graph.add_edge(
                "ACC0", f"ACC{i}",
                relationship_type="TRANSFERRED",
                relationship_id=f"T{i}",
                properties={
                    "currency": "INR",
                    "amount_minor": 100000 if i == 9 else 100
                }
            )

        result = detect_anomalies(graph)

        self.assertEqual(
            result["anomaly_counts"]["transaction_frequency"],
            1
        )

        self.assertEqual(
            result["anomaly_counts"]["transaction_amount"],
            1
        )


if __name__ == "__main__":
    unittest.main()
