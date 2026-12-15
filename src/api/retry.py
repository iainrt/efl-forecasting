import math
import random

from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from src.config import (
    API_MAX_ATTEMPTS,
    API_BACKOFF_BASE,
    API_BACKOFF_MAX,
    API_RETRY_JITTER,
    API_MIN_REQUEST_INTERVAL,
    API_RATE_LIMIT_WAIT,
    API_DAILY_QUOTA_RESERVE,
    API_MAX_SERVER_WAIT,
)


@dataclass(frozen=True)
class RetryPolicy:

    max_attempts: int = API_MAX_ATTEMPTS

    base_delay: float = API_BACKOFF_BASE

    max_delay: float = API_BACKOFF_MAX

    jitter: float = API_RETRY_JITTER

    min_request_interval: float = (
        API_MIN_REQUEST_INTERVAL
    )

    rate_limit_wait: float = API_RATE_LIMIT_WAIT

    daily_quota_reserve: int = (
        API_DAILY_QUOTA_RESERVE
    )

    max_server_wait: float = API_MAX_SERVER_WAIT

    def __post_init__(self) -> None:

        if self.max_attempts < 1:

            raise ValueError(
                "max_attempts must be positive"
            )

        values = (
            self.base_delay,
            self.max_delay,
            self.jitter,
            self.min_request_interval,
            self.rate_limit_wait,
            self.max_server_wait,
        )

        if any(
            not math.isfinite(value) or value < 0
            for value in values
        ):

            raise ValueError(
                "Delay values must be finite "
                "and non-negative"
            )

        if self.base_delay > self.max_delay:

            raise ValueError(
                "base_delay exceeds max_delay"
            )

        if self.daily_quota_reserve < 0:

            raise ValueError(
                "daily_quota_reserve must "
                "be non-negative"
            )

    def calculate_delay(
        self,
        failed_attempt: int,
    ) -> float:

        if failed_attempt < 1:

            raise ValueError(
                "failed_attempt must be positive"
            )

        delay = min(
            self.max_delay,
            self.base_delay
            * (2 ** (failed_attempt - 1)),
        )

        return delay + random.uniform(
            0,
            self.jitter,
        )


def parse_retry_after(
    value: str | None,
) -> float | None:

    if not value:
        return None

    try:

        seconds = float(value)

        if not math.isfinite(seconds):
            return None

        return max(0.0, seconds)

    except ValueError:
        pass

    try:

        retry_at = parsedate_to_datetime(value)

        if retry_at.tzinfo is None:

            retry_at = retry_at.replace(
                tzinfo=timezone.utc
            )

        now = datetime.now(timezone.utc)

        return max(
            0.0,
            (retry_at - now).total_seconds(),
        )

    except (
        ValueError,
        TypeError,
        OverflowError,
    ):

        return None