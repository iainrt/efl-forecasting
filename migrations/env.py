from logging.config import fileConfig

from alembic import context

from src.database.base import Base

import src.database.models


config = context.config

if config.config_file_name is not None:

    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def run_migrations_offline() -> None:

    from src.database.engine import engine

    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={
            "paramstyle": "named",
        },
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():

        context.run_migrations()


def run_migrations(connection) -> None:

    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():

        context.run_migrations()


def run_migrations_online() -> None:

    supplied_connection = config.attributes.get(
        "connection"
    )

    if supplied_connection is not None:

        run_migrations(supplied_connection)

        return

    from src.database.engine import engine

    try:

        with engine.connect() as connection:

            run_migrations(connection)

    finally:

        engine.dispose()


if context.is_offline_mode():

    run_migrations_offline()

else:

    run_migrations_online()