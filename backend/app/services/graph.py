from backend.app.services.serialization import serialize_value


def retrieve_graph(driver, database, case_id, relationship_type=None):
    node_records, _, _ = driver.execute_query(
        """
        MATCH (n {case_id: $case_id})
        RETURN n.id AS id,
               labels(n)[0] AS entity_type,
               properties(n) AS properties
        ORDER BY id
        """,
        case_id=case_id,
        database_=database
    )

    if not node_records:
        return None

    edge_records, _, _ = driver.execute_query(
        """
        MATCH (a)-[r]->(b)
        WHERE a.case_id = $case_id
          AND b.case_id = $case_id
          AND r.case_id = $case_id
          AND ($relationship_type IS NULL
               OR type(r) = $relationship_type)
        RETURN r.id AS id,
               a.id AS source,
               b.id AS target,
               type(r) AS relationship_type,
               properties(r) AS properties
        ORDER BY id
        """,
        case_id=case_id,
        relationship_type=relationship_type,
        database_=database
    )

    nodes = [serialize_value(record.data()) for record in node_records]
    edges = [serialize_value(record.data()) for record in edge_records]

    return {
        "case_id": case_id,
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "nodes": nodes,
        "edges": edges
    }
