from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from src.database.engine import engine


def count_rows(connection):

    return connection.execute(
        text("""
            SELECT COUNT(*)
            FROM transaction_practice
        """)
    ).scalar_one()


def main():

    try:

        with engine.connect() as connection:

            # Create a connection-specific temporary table.

            with connection.begin():

                connection.execute(
                    text("""
                        CREATE TEMP TABLE transaction_practice (
                            id INTEGER PRIMARY KEY,
                            name TEXT NOT NULL
                        )
                        ON COMMIT PRESERVE ROWS
                    """)
                )

            print("Temporary table created.")

            # Exercise 1: Successful transaction.

            with connection.begin():

                connection.execute(
                    text("""
                        INSERT INTO transaction_practice
                        (id, name)
                        VALUES (:id, :name)
                    """),
                    {
                        "id": 1,
                        "name": "Bristol Rovers",
                    },
                )

            with connection.begin():

                print(
                    "\nAfter successful commit:",
                    count_rows(connection),
                )

            # Exercise 2: Explicit rollback.

            transaction = connection.begin()

            connection.execute(
                text("""
                    INSERT INTO transaction_practice
                    (id, name)
                    VALUES (:id, :name)
                """),
                {
                    "id": 2,
                    "name": "Harrogate Town",
                },
            )

            print(
                "\nBefore rollback:",
                count_rows(connection),
            )

            transaction.rollback()

            with connection.begin():

                print(
                    "After rollback:",
                    count_rows(connection),
                )

            # Exercise 3: Automatic rollback on failure.

            try:

                with connection.begin():

                    connection.execute(
                        text("""
                            INSERT INTO transaction_practice
                            (id, name)
                            VALUES (3, 'Team A')
                        """)
                    )

                    # Duplicate primary key.
                    connection.execute(
                        text("""
                            INSERT INTO transaction_practice
                            (id, name)
                            VALUES (1, 'Duplicate Team')
                        """)
                    )

            except IntegrityError:

                print(
                    "\nIntegrityError caught."
                )

                print(
                    "Failed transaction rolled back."
                )

            with connection.begin():

                print(
                    "After failed transaction:",
                    count_rows(connection),
                )

                rows = connection.execute(
                    text("""
                        SELECT id, name
                        FROM transaction_practice
                        ORDER BY id
                    """)
                ).all()

                print("\nFinal table contents:")

                for row in rows:

                    print(row)

            # Explicitly remove the temporary table.

            with connection.begin():

                connection.execute(
                    text("""
                        DROP TABLE pg_temp.transaction_practice
                    """)
                )

            print("\nTemporary table removed.")

    finally:

        engine.dispose()


if __name__ == "__main__":
    main()