from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text

from src.config import BASE_DIR
from src.database.base import Base
from src.database.engine import engine

import src.database.models


def main():

    expected_tables = set(
        Base.metadata.tables.keys()
    )

    config = Config(
        str(BASE_DIR / "alembic.ini")
    )

    script_directory = ScriptDirectory.from_config(
        config
    )

    expected_heads = set(
        script_directory.get_heads()
    )

    try:

        with engine.connect() as connection:

            inspector = inspect(connection)

            actual_tables = set(
                inspector.get_table_names(
                    schema="public"
                )
            )

            football_tables = (
                actual_tables - {"alembic_version"}
            )

            print("Expected football tables:")
            print(sorted(expected_tables))

            print("\nActual football tables:")
            print(sorted(football_tables))

            missing_tables = (
                expected_tables - football_tables
            )

            unexpected_tables = (
                football_tables - expected_tables
            )

            print("\nMissing tables:")
            print(sorted(missing_tables))

            print("\nUnexpected tables:")
            print(sorted(unexpected_tables))

            print("\nColumn counts:")

            schema_valid = (
                not missing_tables
                and not unexpected_tables
            )

            for table_name in sorted(expected_tables):

                if table_name not in football_tables:
                    continue

                expected_columns = set(
                    Base.metadata.tables[
                        table_name
                    ].columns.keys()
                )

                actual_columns = {
                    column["name"]
                    for column in inspector.get_columns(
                        table_name,
                        schema="public",
                    )
                }

                matches = (
                    expected_columns == actual_columns
                )

                schema_valid = schema_valid and matches

                print(
                    f"{table_name:<22}"
                    f"Expected: {len(expected_columns):>2}  "
                    f"Actual: {len(actual_columns):>2}  "
                    f"Match: {matches}"
                )

                if not matches:

                    print(
                        "  Missing:",
                        expected_columns - actual_columns,
                    )

                    print(
                        "  Unexpected:",
                        actual_columns - expected_columns,
                    )

            migration_context = (
                MigrationContext.configure(connection)
            )

            current_heads = set(
                migration_context.get_current_heads()
            )

            print("\nExpected migration heads:")
            print(sorted(expected_heads))

            print("\nApplied migration heads:")
            print(sorted(current_heads))

            revisions_match = (
                current_heads == expected_heads
            )

            print(
                "\nMigration revision matches:",
                revisions_match,
            )

            print("\nTable row counts:")

            for table in Base.metadata.sorted_tables:

                if table.name not in football_tables:
                    continue

                count = connection.execute(
                    text(
                        f'SELECT COUNT(*) '
                        f'FROM public."{table.name}"'
                    )
                ).scalar_one()

                print(
                    f"{table.name:<22}{count:>8}"
                )

            if not schema_valid:
                raise RuntimeError(
                    "Database schema verification failed"
                )

            if not revisions_match:
                raise RuntimeError(
                    "Database migration revision mismatch"
                )

            print("\nDatabase verification successful.")

    finally:

        engine.dispose()


if __name__ == "__main__":
    main()