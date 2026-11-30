from src.database.connection import get_connection


def main():

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                CREATE TEMP TABLE practice_teams (
                    team_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    founded INTEGER
                );
                """
            )

            teams = [
                (1, "Barrow", 1901),
                (2, "Bristol Rovers", 1883),
                (3, "Harrogate Town", 1914),
            ]

            cursor.executemany(
                """
                INSERT INTO practice_teams (
                    team_id,
                    name,
                    founded
                )
                VALUES (%s, %s, %s);
                """,
                teams,
            )

            cursor.execute(
                """
                SELECT team_id, name, founded
                FROM practice_teams
                ORDER BY founded;
                """
            )

            results = cursor.fetchall()

            print("Teams retrieved:")

            for team_id, name, founded in results:
                print(
                    f"{team_id:>3} | "
                    f"{name:<25} | "
                    f"{founded}"
                )

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM practice_teams;
                """
            )

            count = cursor.fetchone()[0]

            print(f"\nTotal teams: {count}")


if __name__ == "__main__":
    main()