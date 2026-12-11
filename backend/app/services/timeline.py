POINT_EVENT_FIELDS = {
    "CALLED": "timestamp",
    "TRANSFERRED": "timestamp",
    "MET": "timestamp",
    "TRAVELED_TO": "timestamp",
    "LOCATED_AT": "timestamp",
    "ASSOCIATED_WITH": "recorded_at"
}

PERIOD_RELATIONSHIPS = {
    "OWNS",
    "WORKS_FOR"
}


def extract_timeline(graph_data):
    events = []

    for edge in graph_data["edges"]:
        relationship_type = edge["relationship_type"]
        properties = edge["properties"]

        event = {
            "id": edge["id"],
            "source": edge["source"],
            "target": edge["target"],
            "relationship_type": relationship_type,
            "properties": properties
        }

        if relationship_type in POINT_EVENT_FIELDS:
            field = POINT_EVENT_FIELDS[relationship_type]
            timestamp = properties.get(field)

            if not timestamp:
                continue

            event.update({
                "event_type": "point",
                "start": timestamp,
                "end": timestamp
            })

        elif relationship_type in PERIOD_RELATIONSHIPS:
            since = properties.get("since")
            until = properties.get("until")

            if not since:
                continue

            event.update({
                "event_type": "period",
                "start": since,
                "end": until or None
            })

        else:
            continue

        events.append(event)

    return events


from datetime import date, datetime, time, timezone


def temporal_sort_key(value):
    if "T" in value:
        parsed = datetime.fromisoformat(value)

        if parsed.tzinfo is None:
            raise ValueError("Timestamp must include timezone information")

        return parsed.astimezone(timezone.utc)

    parsed_date = date.fromisoformat(value)

    return datetime.combine(
        parsed_date,
        time.min,
        tzinfo=timezone.utc
    )


def sort_timeline(events):
    return sorted(
        events,
        key=lambda event: (
            temporal_sort_key(event["start"]),
            event["id"]
        )
    )


def filter_timeline(
    events,
    start_date=None,
    end_date=None,
    relationship_type=None
):
    start = date.fromisoformat(start_date) if start_date else None
    end = date.fromisoformat(end_date) if end_date else None

    if start and end and start > end:
        raise ValueError("Start date cannot exceed end date")

    filtered = []

    for event in events:
        if (
            relationship_type
            and event["relationship_type"] != relationship_type
        ):
            continue

        if event["event_type"] == "point":
            event_date = datetime.fromisoformat(
                event["start"]
            ).date()

            if start and event_date < start:
                continue

            if end and event_date > end:
                continue

        else:
            period_start = date.fromisoformat(event["start"])

            period_end = (
                date.fromisoformat(event["end"])
                if event["end"]
                else None
            )

            if end and period_start > end:
                continue

            if start and period_end and period_end < start:
                continue

        filtered.append(event)

    return sort_timeline(filtered)
