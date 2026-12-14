from collections.abc import Callable
from typing import Any

from src.api.client import APIFootballClient
from src.api.leagues import get_league
from src.api.matches import get_matches
from src.api.teams import get_teams
from src.storage.json_store import load_json, save_json


def validate_response(data: dict) -> None:
    """Validate the structure of an API response."""

    if data.get("errors"):
        raise ValueError(
            f"API response contains errors: {data['errors']}"
        )

    response = data.get("response")

    if not isinstance(response, list):
        raise ValueError("Invalid API response structure")

    if data.get("paging", {}).get("total") != 1:
        raise ValueError(
            "Incomplete response or unsupported pagination"
        )

    if data.get("results") != len(response):
        raise ValueError(
            "Response count does not match results"
        )


def load_or_download(
    filename: str,
    downloader: Callable[[], dict[str, Any]],
    *,
    refresh: bool = False,
) -> dict:
    """Reuse cached API data or download a fresh response."""

    if not refresh:

        try:

            data = load_json(filename)

        except FileNotFoundError:

            pass

        else:

            validate_response(data)

            print(f"Cache hit: {filename}")

            return data

    print(f"Downloading: {filename}")

    data = downloader()

    validate_response(data)

    save_json(data, filename)

    return data


def extract_league(
    client: APIFootballClient,
    league_id: int,
    *,
    refresh: bool = False,
) -> dict:

    return load_or_download(
        filename=f"leagues/{league_id}.json",
        downloader=lambda: get_league(
            client,
            league_id,
        ),
        refresh=refresh,
    )


def extract_teams(
    client: APIFootballClient,
    league_id: int,
    season: int,
    *,
    refresh: bool = False,
) -> dict:

    return load_or_download(
        filename=f"teams/{league_id}/{season}.json",
        downloader=lambda: get_teams(
            client,
            league_id,
            season,
        ),
        refresh=refresh,
    )


def extract_matches(
    client: APIFootballClient,
    league_id: int,
    season: int,
    *,
    refresh: bool = False,
) -> dict:

    return load_or_download(
        filename=f"matches/{league_id}/{season}.json",
        downloader=lambda: get_matches(
            client,
            league_id,
            season,
        ),
        refresh=refresh,
    )