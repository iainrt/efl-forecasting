from src.api.client import APIFootballClient
from src.api.leagues import get_league
from src.config import LEAGUES


def main():
    client = APIFootballClient()

    try:
        for league_name, league_id in LEAGUES.items():

            data = get_league(client, league_id)

            print(f"\n{league_name.upper()}")
            print("-" * 40)

            for league in data["response"]:

                seasons = sorted(
                    season["year"]
                    for season in league["seasons"]
                )

                print(f"League ID: {league_id}")
                print(f"Available seasons: {len(seasons)}")

                if seasons:
                    print(f"Earliest season: {min(seasons)}")
                    print(f"Latest season: {max(seasons)}")

                print(f"Seasons: {seasons}")

    finally:
        client.close()


if __name__ == "__main__":
    main()