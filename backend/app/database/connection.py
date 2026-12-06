import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")


def get_database_name():
    return os.getenv("NEO4J_DATABASE", "neo4j")


def get_driver():
    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")

    if not all([uri, username, password]):
        raise ValueError(
            "Missing Neo4j credentials in .env file."
        )

    return GraphDatabase.driver(
        uri,
        auth=(username, password)
    )


def test_connection():
    with get_driver() as driver:
        driver.verify_connectivity()

        records, _, _ = driver.execute_query(
            "RETURN 'Database connection successful!' AS message",
            database_=get_database_name()
        )

        print(records[0]["message"])


if __name__ == "__main__":
    test_connection()