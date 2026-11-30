from typing import Any

import requests

from src.config import (
    API_FOOTBALL_KEY,
    API_FOOTBALL_BASE_URL,
    API_TIMEOUT,
)


class APIFootballError(Exception):
    """Exception raised when API-Football returns an error."""


class APIFootballClient:

    def __init__(self):
        self.base_url = API_FOOTBALL_BASE_URL.rstrip("/")

        self.session = requests.Session()
        self.session.headers.update({
            "x-apisports-key": API_FOOTBALL_KEY,
        })

    def get(
        self,
        endpoint: str,
        params: dict | None = None,
    ) -> dict[str, Any]:

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        response = self.session.get(
            url,
            params=params,
            timeout=API_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        if data.get("errors"):
            raise APIFootballError(
                f"API error: {data['errors']}"
            )

        return data

    def close(self):
        self.session.close()