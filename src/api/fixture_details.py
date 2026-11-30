from src.api.client import APIFootballClient
from src.api.matches import get_match_details
from src.storage.json_store import load_json, save_json


def get_cached_match_details(
    client: APIFootballClient,
    league_id: int,
    season: int,
    match_ids: list[int],
    *,
    refresh: bool = False,
) -> list[dict]:
    """Retrieve detailed fixtures, using cached data where possible."""

    if not 1 <= len(match_ids) <= 20:
        raise ValueError(
            "Between 1 and 20 match IDs are required"
        )

    if len(match_ids) != len(set(match_ids)):
        raise ValueError("Duplicate match IDs supplied")

    sorted_ids = sorted(match_ids)

    batch_name = "-".join(
        str(match_id)
        for match_id in sorted_ids
    )

    filename = (
        f"match_details/{league_id}/{season}/"
        f"{batch_name}.json"
    )

    if not refresh:

        try:
            data = load_json(filename)

        except FileNotFoundError:
            data = None

    else:
        data = None

    if data is None:

        data = get_match_details(
            client,
            sorted_ids,
        )

        validate_match_details(
            data,
            sorted_ids,
        )

        save_json(data, filename)

    else:

        validate_match_details(
            data,
            sorted_ids,
        )

    return data["response"]


def validate_match_details(
    data: dict,
    requested_ids: list[int],
) -> None:
    """Ensure the API returned exactly the requested fixtures."""

    returned_ids = [
        record["fixture"]["id"]
        for record in data["response"]
    ]

    missing_ids = (
        set(requested_ids) - set(returned_ids)
    )

    unexpected_ids = (
        set(returned_ids) - set(requested_ids)
    )

    duplicate_count = (
        len(returned_ids) - len(set(returned_ids))
    )

    if (
        missing_ids
        or unexpected_ids
        or duplicate_count
        or data["paging"]["total"] != 1
    ):
        raise ValueError(
            "Invalid fixture details response: "
            f"missing={missing_ids}, "
            f"unexpected={unexpected_ids}, "
            f"duplicates={duplicate_count}, "
            f"paging={data['paging']}"
        )