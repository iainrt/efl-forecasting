import json

from src.api.client import APIFootballClient
from src.api.leagues import get_league
from src.config import LEAGUES
from src.storage.json_store import save_json


def main():

    client = APIFootballClient()

    try:
        league_id = LEAGUES["league_two"]

        data = get_league(client, league_id)

        filepath = save_json(
            data,
            f"leagues/{league_id}.json",
        )

        print(f"Saved to: {filepath}")
        print(f"Results: {data['results']}")

        record = data["response"][0]

        print("\nLeague:")
        print(json.dumps(record["league"], indent=4))

        print("\nCountry:")
        print(json.dumps(record["country"], indent=4))

        print("\n2025/26 season:")

        season = next(
            (
                season
                for season in record["seasons"]
                if season["year"] == 2025
            ),
            None,
        )

        print(json.dumps(season, indent=4))

    finally:
        client.close()


if __name__ == "__main__":
    main()