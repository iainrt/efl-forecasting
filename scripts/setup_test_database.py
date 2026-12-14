from alembic import command
from alembic.config import Config

from sqlalchemy import inspect, text

from src.config import BASE_DIR
from src.database.test_engine import create_test_engine


def main():

    engine = create_test_engine()

    try:

        config = Config(
            str(BASE_DIR / "alembic.ini")
        )

        with engine.begin() as connection:

            database, user = connection.execute(
                text(
                    "SELECT current_database(), "
                    "current_user"
                )
            ).one()

            print(f"Database: {database}")
            print(f"User: {user}")

            config.attributes["connection"] = connection

            command.upgrade(
                config,
                "head",
            )

        with engine.connect() as connection:

            inspector = inspect(connection)

            tables = inspector.get_table_names(
                schema="public"
            )

            print("\nTest database tables:")

            for table in sorted(tables):

                print(f"  {table}")

        print("\nTest database setup complete.")

    finally:

        engine.dispose()


if __name__ == "__main__":
    main()