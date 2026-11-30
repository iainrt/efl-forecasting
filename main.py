from src.api.client import APIFootballClient
from src.api.teams import get_teams
from src.api.matches import get_matches
from src.storage.json_store import save_json
from src.config import LEAGUES


def main():

    client = APIFootballClient()

    league_id = LEAGUES["league_two"]
    season = 2025

    try:

        teams = get_teams(
            client,
            league_id,
            season,
        )

        teams_file = save_json(
            teams,
            f"teams/{league_id}/{season}.json",
        )

        print(f"Teams retrieved: {teams['results']}")
        print(f"Saved to: {teams_file}")
        print(f"Pagination: {teams['paging']}")

        matches = get_matches(
            client,
            league_id,
            season,
        )

        matches_file = save_json(
            matches,
            f"matches/{league_id}/{season}.json",
        )

        print(f"Matches retrieved: {matches['results']}")
        print(f"Saved to: {matches_file}")
        print(f"Pagination: {matches['paging']}")

    finally:
        client.close()


if __name__ == "__main__":
    main()