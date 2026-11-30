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

def get_match_statistics(
    client: APIFootballClient,
    match_id: int,
) -> dict:
    """Retrieve detailed statistics for one fixture."""

    return client.get(
        "fixtures/statistics",
        params={"fixture": match_id},
    )


def get_match_details(
    client: APIFootballClient,
    match_ids: list[int],
) -> dict:
    """Retrieve detailed data for up to 20 fixtures."""

    if not 1 <= len(match_ids) <= 20:
        raise ValueError(
            "Between 1 and 20 match IDs are required"
        )

    return client.get(
        "fixtures",
        params={
            "ids": "-".join(
                str(match_id) for match_id in match_ids
            )
        },
    )