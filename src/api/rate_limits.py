from collections.abc import Mapping
from dataclasses import dataclass


def parse_header_int(
    value: str | None,
) -> int | None:

    if value is None:
        return None

    try:
        result = int(value)

    except (ValueError, TypeError):
        return None

    if result < 0:
        return None

    return result


@dataclass
class RateLimitState:

    daily_limit: int | None = None

    daily_remaining: int | None = None

    minute_limit: int | None = None

    minute_remaining: int | None = None

    def update(
        self,
        headers: Mapping[str, str],
    ) -> None:

        normalised = {
            key.lower(): value
            for key, value in headers.items()
        }

        header_fields = {
            "x-ratelimit-requests-limit":
                "daily_limit",

            "x-ratelimit-requests-remaining":
                "daily_remaining",

            "x-ratelimit-limit":
                "minute_limit",

            "x-ratelimit-remaining":
                "minute_remaining",
        }

        for header, field in header_fields.items():

            value = parse_header_int(
                normalised.get(header)
            )

            if value is not None:

                setattr(self, field, value)

    @property
    def daily_used(self) -> int | None:

        if (
            self.daily_limit is None
            or self.daily_remaining is None
        ):
            return None

        return self.daily_limit - self.daily_remaining

    @property
    def daily_usage_pct(self) -> float | None:

        if (
            self.daily_used is None
            or not self.daily_limit
        ):
            return None

        return (
            self.daily_used
            / self.daily_limit
            * 100
        )


@dataclass
class RequestMetrics:

    attempts: int = 0

    responses: int = 0

    successful_requests: int = 0

    retries: int = 0

    rate_limit_responses: int = 0

    transport_errors: int = 0

    failed_requests: int = 0

    sleep_seconds: float = 0.0