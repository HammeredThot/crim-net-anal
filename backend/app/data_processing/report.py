def generate_report(dataset, errors):
    node_counts = {
        file_name: len(records)
        for file_name, records in dataset.get("nodes", {}).items()
    }

    relationship_counts = {
        file_name: len(records)
        for file_name, records in dataset.get(
            "relationships", {}
        ).items()
    }

    total_nodes = sum(node_counts.values())
    total_relationships = sum(relationship_counts.values())

    report = {
        "status": "success" if not errors else "failed",
        "total_files": len(node_counts) + len(relationship_counts),
        "total_nodes": total_nodes,
        "total_relationships": total_relationships,
        "total_records": total_nodes + total_relationships,
        "node_counts": node_counts,
        "relationship_counts": relationship_counts,
        "error_count": len(errors),
        "errors": errors
    }

    return report