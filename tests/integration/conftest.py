import pytest

from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory

from sqlalchemy import text
from sqlalchemy.orm import Session

from src.config import BASE_DIR
from src.database.base import Base
from src.database.test_engine import create_test_engine

import src.database.models


@pytest.fixture(scope="session")
def test_engine():

    engine = create_test_engine()

    try:

        config = Config(
            str(BASE_DIR / "alembic.ini")
        )

        expected_heads = set(
            ScriptDirectory.from_config(
                config
            ).get_heads()
        )

        with engine.connect() as connection:

            current_heads = set(
                MigrationContext.configure(
                    connection
                ).get_current_heads()
            )

            if current_heads != expected_heads:

                pytest.fail(
                    "Test database migrations are not current. "
                    "Run scripts.setup_test_database first."
                )

            for table in Base.metadata.sorted_tables:

                count = connection.execute(
                    text(
                        f'SELECT COUNT(*) '
                        f'FROM public."{table.name}"'
                    )
                ).scalar_one()

                if count != 0:

                    pytest.fail(
                        f"Test database table "
                        f"{table.name} is not empty"
                    )

        yield engine

    finally:

        engine.dispose()


@pytest.fixture
def db_session(test_engine):

    with test_engine.connect() as connection:

        transaction = connection.begin()

        session = Session(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        try:

            yield session

        finally:

            session.close()

            if transaction.is_active:

                transaction.rollback()

@pytest.fixture
def seeded_session(db_session):

    from tests.integration.helpers import (
        seed_reference_data,
    )

    seed_reference_data(db_session)

    return db_session