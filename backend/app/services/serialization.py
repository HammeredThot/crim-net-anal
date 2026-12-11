from neo4j.time import Date, DateTime, Time
from datetime import date, datetime, time


def serialize_value(value):
    if isinstance(value, (Date, DateTime, Time)):
        return value.iso_format()

    if isinstance(value, (date, datetime, time)):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: serialize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [serialize_value(item) for item in value]

    return value
