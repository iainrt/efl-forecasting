from src.api.client import APIFootballClient


def get_matches(
    client: APIFootballClient,
    league_id: int,
    season: int,
) -> dict:

    return client.get(
        "fixtures",
        params={
            "league": league_id,
            "season": season,
        },
    )