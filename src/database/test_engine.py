from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool

from src.config import (
    DB_NAME,
    DB_USER,
    TEST_DB_HOST,
    TEST_DB_PORT,
    TEST_DB_NAME,
    TEST_DB_USER,
    TEST_DB_PASSWORD,
)


def get_test_database_url() -> URL:
    """Return a validated test database URL."""

    if not TEST_DB_PASSWORD:

        raise ValueError(
            "TEST_DB_PASSWORD is missing from .env"
        )

    if TEST_DB_NAME == DB_NAME:

        raise RuntimeError(
            "Test and application database names match"
        )

    if TEST_DB_USER == DB_USER:

        raise RuntimeError(
            "Test and application database users match"
        )

    if TEST_DB_NAME != "efl_forecasting_test":

        raise RuntimeError(
            "Unexpected test database name"
        )

    if TEST_DB_USER != "efl_test_user":

        raise RuntimeError(
            "Unexpected test database user"
        )

    return URL.create(
        drivername="postgresql+psycopg",
        username=TEST_DB_USER,
        password=TEST_DB_PASSWORD,
        host=TEST_DB_HOST,
        port=TEST_DB_PORT,
        database=TEST_DB_NAME,
    )


def create_test_engine() -> Engine:
    """Create and verify an isolated test engine."""

    engine = create_engine(
        get_test_database_url(),
        poolclass=NullPool,
        connect_args={
            "connect_timeout": 10,
        },
    )

    try:

        with engine.connect() as connection:

            database, user = connection.execute(
                text(
                    "SELECT current_database(), "
                    "current_user"
                )
            ).one()

            if database != TEST_DB_NAME:

                raise RuntimeError(
                    "Connected to unexpected database"
                )

            if user != TEST_DB_USER:

                raise RuntimeError(
                    "Connected as unexpected database user"
                )

    except Exception:

        engine.dispose()

        raise

    return engine