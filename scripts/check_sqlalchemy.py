import sqlalchemy
from sqlalchemy import text

from src.database.base import Base
from src.database.engine import engine
from src.database.session import SessionLocal


def main():

    print(
        f"SQLAlchemy version: "
        f"{sqlalchemy.__version__}"
    )

    print(f"Database URL: {engine.url}")
    print(f"Dialect: {engine.dialect.name}")
    print(f"Driver: {engine.dialect.driver}")

    print("\nInitial connection pool:")
    print(engine.pool.status())

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    current_database(),
                    current_user,
                    current_schema(),
                    version()
            """)
        )

        row = result.one()

        print("\nDatabase connection successful")
        print(f"Database: {row[0]}")
        print(f"User: {row[1]}")
        print(f"Schema: {row[2]}")
        print(f"PostgreSQL: {row[3]}")

        print("\nPool while connected:")
        print(engine.pool.status())

    print("\nPool after releasing connection:")
    print(engine.pool.status())

    with SessionLocal() as session:

        result = session.execute(
            text("SELECT 1")
        )

        print(
            "\nSession test:",
            result.scalar_one(),
        )

    print("\nRegistered ORM tables:")
    print(list(Base.metadata.tables))

    engine.dispose()

    print("\nConnection pool disposed.")


if __name__ == "__main__":
    main()