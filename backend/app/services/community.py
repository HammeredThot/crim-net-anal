import networkx as nx


def detect_communities(graph):
    simple_graph = nx.Graph()

    simple_graph.add_nodes_from(graph.nodes())

    simple_graph.add_edges_from(
        (source, target)
        for source, target in graph.edges()
        if source != target
    )

    if simple_graph.number_of_edges() == 0:
        communities = [
            {node} for node in simple_graph.nodes()
        ]
        modularity = None
    else:
        communities = nx.community.louvain_communities(
            simple_graph,
            weight=None,
            resolution=1,
            seed=42
        )

        modularity = nx.community.modularity(
            simple_graph,
            communities,
            weight=None
        )

    communities = sorted(
        communities,
        key=lambda group: (-len(group), sorted(group))
    )

    results = []

    for index, community in enumerate(communities, start=1):
        members = []
        entity_counts = {}

        for node_id in sorted(community):
            data = graph.nodes[node_id]
            entity_type = data["entity_type"]

            members.append({
                "id": node_id,
                "entity_type": entity_type,
                "properties": data["properties"]
            })

            entity_counts[entity_type] = (
                entity_counts.get(entity_type, 0) + 1
            )

        results.append({
            "community_id": index,
            "size": len(community),
            "internal_connections": simple_graph.subgraph(
                community
            ).number_of_edges(),
            "entity_counts": entity_counts,
            "members": members
        })

    return {
        "algorithm": "louvain",
        "total_communities": len(results),
        "total_entities": graph.number_of_nodes(),
        "modularity": modularity,
        "communities": results
    }
