from src.database.connection import get_connection


def main():

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    current_database(),
                    current_user,
                    current_schema(),
                    version();
                """
            )

            result = cursor.fetchone()

            print("Database connection successful")
            print(f"Database: {result[0]}")
            print(f"User: {result[1]}")
            print(f"Schema: {result[2]}")
            print(f"Version: {result[3]}")


if __name__ == "__main__":
    main()