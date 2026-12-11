import networkx as nx


def build_networkx_graph(graph_data):
    graph = nx.MultiDiGraph()

    graph.graph["case_id"] = graph_data["case_id"]

    for node in graph_data["nodes"]:
        graph.add_node(
            node["id"],
            entity_type=node["entity_type"],
            properties=node["properties"]
        )

    for edge in graph_data["edges"]:
        source = edge["source"]
        target = edge["target"]

        if source not in graph or target not in graph:
            raise ValueError(
                f"Invalid relationship endpoints: {edge['id']}"
            )

        graph.add_edge(
            source,
            target,
            key=edge["id"],
            relationship_id=edge["id"],
            relationship_type=edge["relationship_type"],
            properties=edge["properties"]
        )

    return graph


def find_shortest_path(graph, source, target, directed=False):
    if source not in graph:
        raise ValueError(f"Source entity not found: {source}")

    if target not in graph:
        raise ValueError(f"Target entity not found: {target}")

    search_graph = graph if directed else graph.to_undirected(
        as_view=True
    )

    try:
        path = nx.shortest_path(
            search_graph,
            source=source,
            target=target
        )

    except nx.NetworkXNoPath:
        return {
            "found": False,
            "path_length": None,
            "nodes": [],
            "edges": [],
            "directed": directed
        }

    edges = []

    for start, end in zip(path, path[1:]):
        directions = [(start, end)]

        if not directed and start != end:
            directions.append((end, start))

        for u, v in directions:
            relationships = graph.get_edge_data(u, v) or {}

            for key, data in relationships.items():
                edges.append({
                    "id": data["relationship_id"],
                    "source": u,
                    "target": v,
                    "relationship_type": data["relationship_type"],
                    "properties": data["properties"]
                })

    return {
        "found": True,
        "path_length": len(path) - 1,
        "nodes": path,
        "edges": edges,
        "directed": directed
    }


def calculate_centrality(graph):
    simple_graph = nx.Graph()

    simple_graph.add_nodes_from(graph.nodes())

    simple_graph.add_edges_from(
        (source, target)
        for source, target in graph.edges()
        if source != target
    )

    degree_scores = nx.degree_centrality(simple_graph)

    betweenness_scores = nx.betweenness_centrality(
        simple_graph,
        normalized=True
    )

    results = []

    for node_id, data in graph.nodes(data=True):
        results.append({
            "id": node_id,
            "entity_type": data["entity_type"],
            "properties": data["properties"],
            "degree": simple_graph.degree(node_id),
            "degree_centrality": degree_scores[node_id],
            "betweenness_centrality": betweenness_scores[node_id]
        })

    return results
