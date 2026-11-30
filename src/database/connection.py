import psycopg

from src.config import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
)


def get_connection() -> psycopg.Connection:
    """Establish and return a PostgreSQL connection."""

    if not DB_PASSWORD:
        raise ValueError(
            "DB_PASSWORD is missing from .env"
        )

    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=10,
    )