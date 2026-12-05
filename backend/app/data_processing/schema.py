NODE_SCHEMA = {
    "persons": {
        "columns": ["id", "name", "age", "occupation"],
        "required": ["id", "name"]
    },

    "organizations": {
        "columns": ["id", "name", "organization_type"],
        "required": ["id", "name"]
    },

    "phone_numbers": {
        "columns": ["id", "number", "provider"],
        "required": ["id", "number"]
    },

    "bank_accounts": {
        "columns": ["id", "account_number", "bank_name", "account_type"],
        "required": ["id", "account_number"]
    },

    "vehicles": {
        "columns": ["id", "registration_number", "vehicle_type", "model", "color"],
        "required": ["id", "registration_number"]
    },

    "locations": {
        "columns": ["id", "name", "location_type", "city"],
        "required": ["id", "name"]
    }
}


RELATIONSHIP_SCHEMA = {
    "calls": {
        "columns": ["id", "caller_id", "receiver_id", "timestamp", "duration_seconds"],
        "required": ["id", "caller_id", "receiver_id", "timestamp", "duration_seconds"]
    },

    "transactions": {
        "columns": ["id", "sender_id", "receiver_id", "timestamp", "amount_minor", "currency"],
        "required": ["id", "sender_id", "receiver_id", "timestamp", "amount_minor", "currency"]
    },

    "meetings": {
        "columns": ["id", "person1_id", "person2_id", "timestamp", "location_id"],
        "required": ["id", "person1_id", "person2_id", "timestamp"]
    },

    "ownerships": {
        "columns": ["id", "owner_id", "owned_id", "since", "until"],
        "required": ["id", "owner_id", "owned_id"]
    },

    "employment": {
        "columns": ["id", "person_id", "organization_id", "role", "since", "until"],
        "required": ["id", "person_id", "organization_id"]
    },

    "travel": {
        "columns": ["id", "person_id", "location_id", "timestamp", "transport_mode"],
        "required": ["id", "person_id", "location_id", "timestamp"]
    },

    "location_records": {
        "columns": ["id", "entity_id", "location_id", "timestamp"],
        "required": ["id", "entity_id", "location_id", "timestamp"]
    },

    "associations": {
        "columns": ["id", "source_id", "target_id", "association_type", "recorded_at", "description"],
        "required": ["id", "source_id", "target_id", "association_type", "recorded_at"]
    }
}


DATASET_SCHEMA = {
    "nodes": NODE_SCHEMA,
    "relationships": RELATIONSHIP_SCHEMA
}

ID_PREFIXES = {
    "nodes": {
        "persons": "P",
        "organizations": "ORG",
        "phone_numbers": "PH",
        "bank_accounts": "ACC",
        "vehicles": "V",
        "locations": "L"
    },

    "relationships": {
        "calls": "C",
        "transactions": "T",
        "meetings": "M",
        "ownerships": "OW",
        "employment": "W",
        "travel": "TR",
        "location_records": "LA",
        "associations": "AS"
    }
}

RELATIONSHIP_ENDPOINTS = {
    "calls": {
        "caller_id": ["phone_numbers"],
        "receiver_id": ["phone_numbers"]
    },

    "transactions": {
        "sender_id": ["bank_accounts"],
        "receiver_id": ["bank_accounts"]
    },

    "meetings": {
        "person1_id": ["persons"],
        "person2_id": ["persons"],
        "location_id": ["locations"]
    },

    "ownerships": {
        "owner_id": ["persons", "organizations"],
        "owned_id": ["phone_numbers", "bank_accounts", "vehicles"]
    },

    "employment": {
        "person_id": ["persons"],
        "organization_id": ["organizations"]
    },

    "travel": {
        "person_id": ["persons"],
        "location_id": ["locations"]
    },

    "location_records": {
        "entity_id": ["persons", "organizations", "vehicles"],
        "location_id": ["locations"]
    },

    "associations": {
        "source_id": ["persons", "organizations"],
        "target_id": ["persons", "organizations"]
    }
}

SYMMETRIC_RELATIONSHIPS = {
    "meetings": ("person1_id", "person2_id"),
    "associations": ("source_id", "target_id")
}

NUMERIC_FIELDS = {
    "nodes": {
        "persons": {
            "age": {
                "type": int,
                "minimum": 0
            }
        }
    },

    "relationships": {
        "calls": {
            "duration_seconds": {
                "type": int,
                "minimum": 0
            }
        },

        "transactions": {
            "amount_minor": {
                "type": int,
                "minimum": 1
            }
        }
    }
}

TEMPORAL_FIELDS = {
    "relationships": {
        "calls": {
            "timestamp": "datetime"
        },

        "transactions": {
            "timestamp": "datetime"
        },

        "meetings": {
            "timestamp": "datetime"
        },

        "ownerships": {
            "since": "date",
            "until": "date"
        },

        "employment": {
            "since": "date",
            "until": "date"
        },

        "travel": {
            "timestamp": "datetime"
        },

        "location_records": {
            "timestamp": "datetime"
        },

        "associations": {
            "recorded_at": "datetime"
        }
    }
}

DATE_RANGE_FIELDS = {
    "ownerships": ("since", "until"),
    "employment": ("since", "until")
}

SUPPORTED_CURRENCIES = {"INR"}

MAX_INTEGER = 2**63 - 1