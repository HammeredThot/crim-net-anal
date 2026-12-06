from backend.app.database.connection import (
    get_driver,
    get_database_name
)


NODE_LABELS = {
    "persons": "Person",
    "organizations": "Organization",
    "phone_numbers": "PhoneNumber",
    "bank_accounts": "BankAccount",
    "vehicles": "Vehicle",
    "locations": "Location"
}

RELATIONSHIP_TYPES = {
    "calls": "CALLED",
    "transactions": "TRANSFERRED",
    "meetings": "MET",
    "ownerships": "OWNS",
    "employment": "WORKS_FOR",
    "travel": "TRAVELED_TO",
    "location_records": "LOCATED_AT",
    "associations": "ASSOCIATED_WITH"
}


def create_node_constraints():
    with get_driver() as driver:

        for dataset, label in NODE_LABELS.items():

            constraint_name = f"{dataset}_unique_id"

            query = f"""
            CREATE CONSTRAINT {constraint_name} IF NOT EXISTS
            FOR (n:{label})
            REQUIRE (n.case_id, n.id) IS UNIQUE
            """

            driver.execute_query(
                query,
                database_=get_database_name()
            )

            print(f"Constraint ensured: {constraint_name}")

    print("\nAll node constraints are ready.")

def create_relationship_constraints():
    with get_driver() as driver:

        for dataset, relationship_type in RELATIONSHIP_TYPES.items():

            constraint_name = f"{dataset}_unique_id"

            query = f"""
            CREATE CONSTRAINT {constraint_name} IF NOT EXISTS
            FOR ()-[r:{relationship_type}]-()
            REQUIRE (r.case_id, r.id) IS UNIQUE
            """

            driver.execute_query(
                query,
                database_=get_database_name()
            )

            print(f"Constraint ensured: {constraint_name}")

    print("\nAll relationship constraints are ready.")

if __name__ == "__main__":
    create_node_constraints()
    create_relationship_constraints()