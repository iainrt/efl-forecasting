from src.api.client import APIFootballClient


def get_league(
    client: APIFootballClient,
    league_id: int,
) -> dict:

    return client.get(
        "leagues",
        params={"id": league_id},
    )