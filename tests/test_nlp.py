import unittest

from backend.app.services.nlp import (
    extract_entities,
    extract_relationships,
    analyze_text,
)


class TestNLP(unittest.TestCase):

    def test_entity_extraction(self):
        entities = extract_entities("Arun Mehta traveled to Mumbai.")

        names = {entity["text"] for entity in entities}

        self.assertIn("Arun Mehta", names)
        self.assertIn("Mumbai", names)

    def test_relationship_extraction(self):
        relationships = extract_relationships(
            "Arun Mehta met Ravi Kumar."
        )

        self.assertEqual(len(relationships), 1)
        self.assertEqual(relationships[0]["relationship_type"], "MET")
        self.assertFalse(relationships[0]["verified"])

    def test_analyze_text(self):
        result = analyze_text("Arun Mehta met Ravi Kumar.")

        self.assertEqual(result["total_entities"], 2)
        self.assertEqual(result["total_relationships"], 1)
        self.assertIn("disclaimer", result)

    def test_empty_text(self):
        with self.assertRaises(ValueError):
            analyze_text("")

    def test_whitespace_text(self):
        with self.assertRaises(ValueError):
            analyze_text("   ")

    def test_text_length_limit(self):
        with self.assertRaises(ValueError):
            analyze_text("a" * 20001)


if __name__ == "__main__":
    unittest.main()
