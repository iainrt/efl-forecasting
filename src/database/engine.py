from sqlalchemy import URL, create_engine

from src.config import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
)


def get_database_url() -> URL:
    """Construct the PostgreSQL connection URL."""

    if not DB_PASSWORD:
        raise ValueError(
            "DB_PASSWORD is missing from .env"
        )

    return URL.create(
        drivername="postgresql+psycopg",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
    )


engine = create_engine(
    get_database_url(),
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    pool_timeout=30,
    connect_args={
        "connect_timeout": 10,
    },
)