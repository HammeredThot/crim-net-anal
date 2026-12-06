import os
import unittest
import shutil

from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from backend.app.database.connection import (
    get_driver,
    get_database_name
)

from backend.app.database.importer import (
    import_case,
    import_graph
)

from backend.app.data_processing.pipeline import process_dataset


@unittest.skipUnless(
    os.getenv("RUN_NEO4J_TESTS") == "1",
    "Neo4j integration tests are disabled"
)
class TestDatabaseIntegration(unittest.TestCase):

    def test_database_connectivity(self):

        with get_driver() as driver:

            driver.verify_connectivity()

            records, _, _ = driver.execute_query(
                "RETURN 1 AS result",
                database_=get_database_name()
            )

            self.assertEqual(records[0]["result"], 1)

    def delete_test_case(self, case_id):

        with get_driver() as driver:

            driver.execute_query(
                """
                MATCH (n {case_id: $case_id})
                DETACH DELETE n
                """,
                case_id=case_id,
                database_=get_database_name()
            )

    def get_case_counts(self, case_id):

        with get_driver() as driver:

            nodes, _, _ = driver.execute_query(
                """
                MATCH (n {case_id: $case_id})
                RETURN count(n) AS total
                """,
                case_id=case_id,
                database_=get_database_name()
            )

            relationships, _, _ = driver.execute_query(
                """
                MATCH ()-[r {case_id: $case_id}]->()
                RETURN count(r) AS total
                """,
                case_id=case_id,
                database_=get_database_name()
            )

            return (
                nodes[0]["total"],
                relationships[0]["total"]
            )

    def test_graph_import(self):

        case_id = f"case_test_{uuid4().hex}"

        self.addCleanup(self.delete_test_case, case_id)

        with TemporaryDirectory() as temp_dir:

            case_path = Path(temp_dir) / case_id

            shutil.copytree("data/case_001", case_path)

            result = import_case(case_path)

            self.assertTrue(result["success"])

            self.assertEqual(
                result["import_summary"]["total_nodes"],
                98
            )

            self.assertEqual(
                result["import_summary"]["total_relationships"],
                322
            )

            self.assertEqual(
                self.get_case_counts(case_id),
                (98, 322)
            )

    def test_repeated_import(self):

        case_id = f"case_test_{uuid4().hex}"

        self.addCleanup(self.delete_test_case, case_id)

        with TemporaryDirectory() as temp_dir:

            case_path = Path(temp_dir) / case_id

            shutil.copytree("data/case_001", case_path)

            first_result = import_case(case_path)

            self.assertTrue(first_result["success"])

            self.assertEqual(
                self.get_case_counts(case_id),
                (98, 322)
            )

            second_result = import_case(case_path)

            self.assertTrue(second_result["success"])

            self.assertEqual(
                self.get_case_counts(case_id),
                (98, 322)
            )

    def test_case_isolation(self):

        case_id_1 = f"case_test_{uuid4().hex}"
        case_id_2 = f"case_test_{uuid4().hex}"

        self.addCleanup(self.delete_test_case, case_id_1)
        self.addCleanup(self.delete_test_case, case_id_2)

        with TemporaryDirectory() as temp_dir:

            case_path_1 = Path(temp_dir) / case_id_1
            case_path_2 = Path(temp_dir) / case_id_2

            shutil.copytree("data/case_001", case_path_1)
            shutil.copytree("data/case_001", case_path_2)

            self.assertTrue(import_case(case_path_1)["success"])
            self.assertTrue(import_case(case_path_2)["success"])

            self.assertEqual(
                self.get_case_counts(case_id_1),
                (98, 322)
            )

            self.assertEqual(
                self.get_case_counts(case_id_2),
                (98, 322)
            )

            with get_driver() as driver:

                records, _, _ = driver.execute_query(
                    """
                    MATCH (source)-[r]->(target)
                    WHERE r.case_id IN $case_ids
                       OR source.case_id IN $case_ids
                       OR target.case_id IN $case_ids
                    WITH source, r, target
                    WHERE source.case_id IS NULL
                       OR target.case_id IS NULL
                       OR r.case_id IS NULL
                       OR source.case_id <> r.case_id
                       OR target.case_id <> r.case_id
                    RETURN count(r) AS total
                    """,
                    case_ids=[case_id_1, case_id_2],
                    database_=get_database_name()
                )

                self.assertEqual(records[0]["total"], 0)

    def test_invalid_dataset_rejection(self):

        case_id = f"case_test_{uuid4().hex}"

        self.addCleanup(self.delete_test_case, case_id)

        with TemporaryDirectory() as temp_dir:

            case_path = Path(temp_dir) / case_id

            shutil.copytree("data/case_001", case_path)

            file_path = case_path / "nodes" / "persons.csv"

            file_path.write_text(
                "id,name,age,occupation\n"
                "P001,Test Person,-10,Engineer\n",
                encoding="utf-8"
            )

            result = import_case(case_path)

            self.assertFalse(result["success"])

            self.assertIsNone(result["import_summary"])

            self.assertGreater(
                result["report"]["error_count"],
                0
            )

            self.assertEqual(
                self.get_case_counts(case_id),
                (0, 0)
            )

    def test_transaction_rollback(self):

        case_id = f"case_test_{uuid4().hex}"

        self.addCleanup(self.delete_test_case, case_id)

        with TemporaryDirectory() as temp_dir:

            case_path = Path(temp_dir) / case_id

            shutil.copytree("data/case_001", case_path)

            processed = process_dataset(case_path)

            self.assertIsNotNone(processed["dataset"])

            dataset = processed["dataset"]

            dataset["relationships"]["calls"][0]["receiver_id"] = "PH_INVALID"

            with get_driver() as driver:

                with driver.session(
                    database=get_database_name()
                ) as session:

                    with self.assertRaisesRegex(
                        ValueError,
                        "Relationship import count mismatch for calls"
                    ):
                        session.execute_write(
                            import_graph,
                            dataset
                        )

            self.assertEqual(
                self.get_case_counts(case_id),
                (0, 0)
            )
            
if __name__ == "__main__":
    unittest.main()