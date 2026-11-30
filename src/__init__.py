from src.api.client import APIFootballClient


def get_teams(
    client: APIFootballClient,
    league_id: int,
    season: int,
) -> dict:

    return client.get(
        "teams",
        params={
            "league": league_id,
            "season": season,
        },
    )