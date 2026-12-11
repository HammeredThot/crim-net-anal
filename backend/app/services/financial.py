def filter_transactions(
    graph_data,
    min_amount_minor=None,
    max_amount_minor=None,
    currency=None
):
    if min_amount_minor is not None and min_amount_minor < 0:
        raise ValueError("Minimum amount cannot be negative")

    if max_amount_minor is not None and max_amount_minor < 0:
        raise ValueError("Maximum amount cannot be negative")

    if (
        min_amount_minor is not None
        and max_amount_minor is not None
        and min_amount_minor > max_amount_minor
    ):
        raise ValueError("Minimum amount cannot exceed maximum amount")

    if currency is not None:
        currency = currency.strip().upper()

    if currency is None and (
        min_amount_minor is not None
        or max_amount_minor is not None
    ):
        raise ValueError("Currency is required for amount filtering")

    transactions = []

    for edge in graph_data["edges"]:
        if edge["relationship_type"] != "TRANSFERRED":
            continue

        properties = edge["properties"]

        amount = properties["amount_minor"]
        transaction_currency = properties["currency"]

        if currency is not None and transaction_currency != currency:
            continue

        if min_amount_minor is not None and amount < min_amount_minor:
            continue

        if max_amount_minor is not None and amount > max_amount_minor:
            continue

        transactions.append(edge)

    return transactions


def summarize_transactions(transactions):
    accounts = set()
    currency_totals = {}

    for transaction in transactions:
        accounts.add(transaction["source"])
        accounts.add(transaction["target"])

        properties = transaction["properties"]
        currency = properties["currency"]
        amount = properties["amount_minor"]

        if currency not in currency_totals:
            currency_totals[currency] = {
                "transaction_count": 0,
                "total_amount_minor": 0,
                "min_amount_minor": amount,
                "max_amount_minor": amount
            }

        summary = currency_totals[currency]

        summary["transaction_count"] += 1
        summary["total_amount_minor"] += amount

        summary["min_amount_minor"] = min(
            summary["min_amount_minor"], amount
        )

        summary["max_amount_minor"] = max(
            summary["max_amount_minor"], amount
        )

    return {
        "total_transactions": len(transactions),
        "unique_accounts": len(accounts),
        "currency_totals": currency_totals
    }


def find_transaction_chains(
    transactions,
    source,
    target,
    max_hops=4,
    limit=20
):
    from datetime import datetime

    if not 1 <= max_hops <= 6:
        raise ValueError("Maximum hops must be between 1 and 6")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")

    if source == target:
        raise ValueError("Source and target must be different")

    outgoing = {}

    for transaction in transactions:
        outgoing.setdefault(
            transaction["source"], []
        ).append(transaction)

    def get_timestamp(transaction):
        return datetime.fromisoformat(
            transaction["properties"]["timestamp"]
        )

    for edges in outgoing.values():
        edges.sort(
            key=lambda edge: (get_timestamp(edge), edge["id"])
        )

    chains = []

    def search(current, accounts, edges, last_time, currency):
        if len(chains) >= limit:
            return

        if current == target:
            chains.append({
                "nodes": accounts.copy(),
                "edges": edges.copy(),
                "path_length": len(edges),
                "currency": currency
            })
            return

        if len(edges) >= max_hops:
            return

        for transaction in outgoing.get(current, []):
            next_account = transaction["target"]
            timestamp = get_timestamp(transaction)
            next_currency = transaction["properties"]["currency"]

            if next_account in accounts:
                continue

            if last_time is not None and timestamp < last_time:
                continue

            if currency is not None and next_currency != currency:
                continue

            search(
                next_account,
                accounts + [next_account],
                edges + [transaction],
                timestamp,
                next_currency
            )

            if len(chains) >= limit:
                return

    search(source, [source], [], None, None)

    return chains
