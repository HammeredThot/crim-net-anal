from pathlib import Path
from pprint import pprint

from backend.app.database.connection import (
    get_driver,
    get_database_name
)

from backend.app.database.constraints import (
    NODE_LABELS,
    RELATIONSHIP_TYPES
)
from backend.app.data_processing.pipeline import process_dataset

RELATIONSHIP_FIELDS = {
    "calls": ("caller_id", "receiver_id"),
    "transactions": ("sender_id", "receiver_id"),
    "meetings": ("person1_id", "person2_id"),
    "ownerships": ("owner_id", "owned_id"),
    "employment": ("person_id", "organization_id"),
    "travel": ("person_id", "location_id"),
    "location_records": ("entity_id", "location_id"),
    "associations": ("source_id", "target_id")
}

def import_nodes(transaction, dataset):

    node_counts = {}

    for dataset_name, label in NODE_LABELS.items():

        records = dataset["nodes"][dataset_name]

        query = f"""
        UNWIND $records AS record

        MERGE (n:{label} {{
            case_id: record.case_id,
            id: record.id
        }})

        SET n = record

        RETURN count(n) AS total
        """

        result = transaction.run(
            query,
            records=records
        )

        node_counts[dataset_name] = result.single()["total"]

    return node_counts

def import_relationships(transaction, dataset):

    relationship_counts = {}

    for dataset_name, relationship_type in RELATIONSHIP_TYPES.items():

        records = dataset["relationships"][dataset_name]

        source_field, target_field = RELATIONSHIP_FIELDS[dataset_name]

        query = f"""
        UNWIND $records AS record

        MATCH (source {{
            case_id: record.case_id,
            id: record.{source_field}
        }})

        MATCH (target {{
            case_id: record.case_id,
            id: record.{target_field}
        }})

        MERGE (source)-[r:{relationship_type} {{
            case_id: record.case_id,
            id: record.id
        }}]->(target)

        SET r = record

        RETURN count(r) AS total
        """

        result = transaction.run(
            query,
            records=records
        )

        total = result.single()["total"]

        if total != len(records):
            raise ValueError(
                f"Relationship import count mismatch for "
                f"{dataset_name}: expected {len(records)}, "
                f"processed {total}"
            )

        relationship_counts[dataset_name] = total

    return relationship_counts

def import_graph(transaction, dataset):

    node_counts = import_nodes(transaction, dataset)

    relationship_counts = import_relationships(
        transaction,
        dataset
    )

    return {
        "nodes": node_counts,
        "relationships": relationship_counts,
        "total_nodes": sum(node_counts.values()),
        "total_relationships": sum(
            relationship_counts.values()
        )
    }

def import_case(case_path):

    processed = process_dataset(case_path)

    dataset = processed["dataset"]
    report = processed["report"]

    if dataset is None:
        return {
            "success": False,
            "report": report,
            "import_summary": None
        }

    with get_driver() as driver:

        with driver.session(
            database=get_database_name()
        ) as session:

            import_summary = session.execute_write(
                import_graph,
                dataset
            )

    return {
        "success": True,
        "report": report,
        "import_summary": import_summary
    }

if __name__ == "__main__":

    project_root = Path(__file__).resolve().parents[3]

    case_path = project_root / "data" / "case_001"

    result = import_case(case_path)

    if result["success"]:
        print("\nGraph import successful!\n")
        pprint(result["import_summary"])

    else:
        print("\nGraph import failed!\n")
        pprint(result["report"])