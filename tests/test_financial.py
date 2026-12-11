import unittest

from backend.app.services.financial import (
    filter_transactions,
    summarize_transactions,
    find_transaction_chains
)


class TestFinancial(unittest.TestCase):

    def setUp(self):
        def transaction(id, source, target, day, amount, currency="INR"):
            return {
                "id": id,
                "source": source,
                "target": target,
                "relationship_type": "TRANSFERRED",
                "properties": {
                    "timestamp": f"2026-01-{day:02d}T10:00:00+05:30",
                    "amount_minor": amount,
                    "currency": currency
                }
            }

        self.transactions = [
            transaction("T001", "A", "B", 1, 1000000),
            transaction("T002", "B", "C", 3, 2000000),
            transaction("T003", "C", "D", 5, 3000000),
            transaction("T004", "B", "D", 4, 4000000),
            transaction("T005", "C", "D", 2, 5000000),
            transaction("T006", "B", "D", 6, 6000000, "USD"),
            transaction("T007", "C", "A", 7, 7000000)
        ]

        self.graph_data = {
            "edges": self.transactions + [
                {
                    "id": "C001",
                    "relationship_type": "CALLED",
                    "properties": {}
                }
            ]
        }

    def test_all_transactions(self):
        result = filter_transactions(self.graph_data)
        self.assertEqual(len(result), 7)

    def test_currency_filter(self):
        result = filter_transactions(self.graph_data, currency="INR")
        self.assertEqual(len(result), 6)

    def test_currency_normalization(self):
        result = filter_transactions(self.graph_data, currency=" usd ")
        self.assertEqual(len(result), 1)

    def test_minimum_amount(self):
        result = filter_transactions(
            self.graph_data,
            min_amount_minor=4000000,
            currency="INR"
        )
        self.assertEqual(len(result), 3)

    def test_maximum_amount(self):
        result = filter_transactions(
            self.graph_data,
            max_amount_minor=2000000,
            currency="INR"
        )
        self.assertEqual(len(result), 2)

    def test_amount_range(self):
        result = filter_transactions(
            self.graph_data,
            min_amount_minor=2000000,
            max_amount_minor=4000000,
            currency="INR"
        )
        self.assertEqual(len(result), 3)

    def test_invalid_amount_range(self):
        with self.assertRaises(ValueError):
            filter_transactions(
                self.graph_data,
                min_amount_minor=500,
                max_amount_minor=100,
                currency="INR"
            )

    def test_negative_minimum(self):
        with self.assertRaises(ValueError):
            filter_transactions(
                self.graph_data,
                min_amount_minor=-1,
                currency="INR"
            )

    def test_negative_maximum(self):
        with self.assertRaises(ValueError):
            filter_transactions(
                self.graph_data,
                max_amount_minor=-1,
                currency="INR"
            )

    def test_missing_currency(self):
        with self.assertRaises(ValueError):
            filter_transactions(
                self.graph_data,
                min_amount_minor=100
            )

    def test_no_matching_transactions(self):
        result = filter_transactions(self.graph_data, currency="EUR")
        self.assertEqual(result, [])

    def test_summary(self):
        result = summarize_transactions(self.transactions)

        self.assertEqual(result["total_transactions"], 7)
        self.assertEqual(result["unique_accounts"], 4)

        inr = result["currency_totals"]["INR"]
        usd = result["currency_totals"]["USD"]

        self.assertEqual(inr["transaction_count"], 6)
        self.assertEqual(inr["total_amount_minor"], 22000000)
        self.assertEqual(inr["min_amount_minor"], 1000000)
        self.assertEqual(inr["max_amount_minor"], 7000000)
        self.assertEqual(usd["total_amount_minor"], 6000000)

    def test_empty_summary(self):
        result = summarize_transactions([])

        self.assertEqual(result["total_transactions"], 0)
        self.assertEqual(result["unique_accounts"], 0)
        self.assertEqual(result["currency_totals"], {})

    def test_valid_chains(self):
        chains = find_transaction_chains(self.transactions, "A", "D")

        self.assertEqual(len(chains), 2)

        self.assertEqual(
            [e["id"] for e in chains[0]["edges"]],
            ["T001", "T002", "T003"]
        )

        self.assertEqual(
            [e["id"] for e in chains[1]["edges"]],
            ["T001", "T004"]
        )

    def test_reverse_direction(self):
        chains = find_transaction_chains(self.transactions, "D", "A")
        self.assertEqual(chains, [])

    def test_chronological_order(self):
        chains = find_transaction_chains(self.transactions, "A", "D")

        for chain in chains:
            self.assertNotIn("T005", [e["id"] for e in chain["edges"]])

    def test_currency_consistency(self):
        chains = find_transaction_chains(self.transactions, "A", "D")

        for chain in chains:
            currencies = {
                e["properties"]["currency"]
                for e in chain["edges"]
            }
            self.assertEqual(len(currencies), 1)

    def test_no_repeated_accounts(self):
        chains = find_transaction_chains(self.transactions, "A", "D")

        for chain in chains:
            self.assertEqual(
                len(chain["nodes"]),
                len(set(chain["nodes"]))
            )

    def test_maximum_hops(self):
        chains = find_transaction_chains(
            self.transactions, "A", "D", max_hops=2
        )
        self.assertEqual(len(chains), 1)
        self.assertEqual(chains[0]["path_length"], 2)

    def test_result_limit(self):
        chains = find_transaction_chains(
            self.transactions, "A", "D", limit=1
        )
        self.assertEqual(len(chains), 1)

    def test_invalid_hops(self):
        with self.assertRaises(ValueError):
            find_transaction_chains(
                self.transactions, "A", "D", max_hops=7
            )

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            find_transaction_chains(
                self.transactions, "A", "D", limit=0
            )

    def test_same_account(self):
        with self.assertRaises(ValueError):
            find_transaction_chains(self.transactions, "A", "A")

    def test_empty_transactions(self):
        chains = find_transaction_chains([], "A", "D")
        self.assertEqual(chains, [])


if __name__ == "__main__":
    unittest.main()
