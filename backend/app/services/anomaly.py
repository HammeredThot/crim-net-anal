from math import isfinite
from statistics import mean, pstdev


def detect_high_outliers(values, threshold=2.5):
    if not isfinite(threshold) or threshold <= 0:
        raise ValueError("Threshold must be positive and finite")

    if any(not isfinite(value) for value in values.values()):
        raise ValueError("Values must be finite")

    if len(values) < 5:
        return []

    average = mean(values.values())
    deviation = pstdev(values.values())

    if deviation == 0:
        return []

    anomalies = []

    for item_id, value in values.items():
        z_score = (value - average) / deviation

        if z_score >= threshold:
            anomalies.append({
                "id": item_id,
                "value": value,
                "mean": round(average, 4),
                "standard_deviation": round(deviation, 4),
                "z_score": round(z_score, 4),
                "threshold": threshold,
                "sample_size": len(values)
            })

    return sorted(
        anomalies,
        key=lambda item: (-item["z_score"], item["id"])
    )


def detect_degree_anomalies(graph, threshold=2.5):
    groups = {}

    for node_id, data in graph.nodes(data=True):
        entity_type = data["entity_type"]

        neighbors = (
            set(graph.predecessors(node_id)) |
            set(graph.successors(node_id))
        )

        neighbors.discard(node_id)

        groups.setdefault(entity_type, {})[node_id] = len(neighbors)

    anomalies = []

    for entity_type, values in groups.items():
        results = detect_high_outliers(values, threshold)

        for result in results:
            node_data = graph.nodes[result["id"]]

            anomalies.append({
                **result,
                "anomaly_type": "degree",
                "entity_type": entity_type,
                "properties": node_data["properties"],
                "description": (
                    "Unusually high number of unique connected entities"
                )
            })

    return sorted(
        anomalies,
        key=lambda item: (-item["z_score"], item["id"])
    )


def detect_communication_anomalies(graph, threshold=2.5):
    call_counts = {
        node_id: 0
        for node_id, data in graph.nodes(data=True)
        if data["entity_type"] == "PhoneNumber"
    }

    for source, target, data in graph.edges(data=True):
        if data["relationship_type"] != "CALLED":
            continue

        for node_id in {source, target}:
            if node_id in call_counts:
                call_counts[node_id] += 1

    results = detect_high_outliers(call_counts, threshold)

    return [
        {
            **result,
            "anomaly_type": "communication_frequency",
            "entity_type": "PhoneNumber",
            "properties": graph.nodes[result["id"]]["properties"],
            "description": (
                "Unusually high number of recorded calls"
            )
        }
        for result in results
    ]


def detect_transaction_frequency_anomalies(graph, threshold=2.5):
    transaction_counts = {
        node_id: 0
        for node_id, data in graph.nodes(data=True)
        if data["entity_type"] == "BankAccount"
    }

    for source, target, data in graph.edges(data=True):
        if data["relationship_type"] != "TRANSFERRED":
            continue

        for node_id in {source, target}:
            if node_id in transaction_counts:
                transaction_counts[node_id] += 1

    results = detect_high_outliers(
        transaction_counts, threshold
    )

    return [
        {
            **result,
            "anomaly_type": "transaction_frequency",
            "entity_type": "BankAccount",
            "properties": graph.nodes[result["id"]]["properties"],
            "description": (
                "Unusually high number of recorded transactions"
            )
        }
        for result in results
    ]


def detect_transaction_amount_anomalies(graph, threshold=2.5):
    currency_groups = {}
    transaction_details = {}

    for source, target, data in graph.edges(data=True):
        if data["relationship_type"] != "TRANSFERRED":
            continue

        properties = data["properties"]
        transaction_id = data["relationship_id"]

        currency = properties["currency"]
        amount = properties["amount_minor"]

        currency_groups.setdefault(currency, {})[
            transaction_id
        ] = amount

        transaction_details[transaction_id] = {
            "source": source,
            "target": target,
            "properties": properties,
            "currency": currency
        }

    anomalies = []

    for currency, values in currency_groups.items():
        results = detect_high_outliers(values, threshold)

        for result in results:
            anomalies.append({
                **result,
                **transaction_details[result["id"]],
                "anomaly_type": "transaction_amount",
                "relationship_type": "TRANSFERRED",
                "description": (
                    "Unusually large recorded transaction amount"
                )
            })

    return sorted(
        anomalies,
        key=lambda item: (-item["z_score"], item["id"])
    )


def detect_anomalies(graph, threshold=2.5):
    if not isfinite(threshold) or threshold <= 0:
        raise ValueError("Threshold must be positive and finite")

    groups = {
        "degree": detect_degree_anomalies(graph, threshold),
        "communication_frequency": detect_communication_anomalies(
            graph, threshold
        ),
        "transaction_frequency": detect_transaction_frequency_anomalies(
            graph, threshold
        ),
        "transaction_amount": detect_transaction_amount_anomalies(
            graph, threshold
        )
    }

    anomalies = [
        anomaly
        for results in groups.values()
        for anomaly in results
    ]

    anomalies.sort(
        key=lambda item: (
            -item["z_score"],
            item["anomaly_type"],
            item["id"]
        )
    )

    return {
        "algorithm": "z_score",
        "threshold": threshold,
        "total_entities": graph.number_of_nodes(),
        "total_relationships": graph.number_of_edges(),
        "total_anomalies": len(anomalies),
        "anomaly_counts": {
            category: len(results)
            for category, results in groups.items()
        },
        "anomalies": anomalies,
        "disclaimer": (
            "Anomalies indicate statistical deviations, "
            "not evidence of criminal activity."
        )
    }
