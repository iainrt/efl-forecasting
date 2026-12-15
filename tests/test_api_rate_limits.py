import pytest

from src.api.rate_limits import (
    RateLimitState,
    RequestMetrics,
    parse_header_int,
)


@pytest.mark.parametrize(
    "value,expected",
    [
        ("7500", 7500),
        ("0", 0),
        ("300", 300),
        ("-1", None),
        ("invalid", None),
        ("1.5", None),
        ("", None),
        (None, None),
    ],
)
def test_parse_header_int(value, expected):

    assert parse_header_int(value) == expected


def test_rate_limit_headers():

    state = RateLimitState()

    state.update({
        "x-ratelimit-requests-limit": "7500",
        "x-ratelimit-requests-remaining": "7000",
        "X-RateLimit-Limit": "300",
        "X-RateLimit-Remaining": "250",
    })

    assert state.daily_limit == 7500

    assert state.daily_remaining == 7000

    assert state.minute_limit == 300

    assert state.minute_remaining == 250

    assert state.daily_used == 500

    assert state.daily_usage_pct == pytest.approx(
        6.6666667
    )


def test_missing_headers_preserve_state():

    state = RateLimitState(
        daily_limit=7500,
        daily_remaining=7000,
    )

    state.update({})

    assert state.daily_remaining == 7000


def test_invalid_headers_preserve_state():

    state = RateLimitState(
        daily_remaining=7000,
    )

    state.update({
        "x-ratelimit-requests-remaining":
            "invalid",
    })

    assert state.daily_remaining == 7000


def test_zero_remaining_is_valid():

    state = RateLimitState(
        daily_remaining=10,
    )

    state.update({
        "x-ratelimit-requests-remaining": "0",
    })

    assert state.daily_remaining == 0


def test_unknown_usage():

    state = RateLimitState()

    assert state.daily_used is None

    assert state.daily_usage_pct is None


def test_request_metrics_defaults():

    metrics = RequestMetrics()

    assert metrics.attempts == 0

    assert metrics.retries == 0

    assert metrics.failed_requests == 0

    assert metrics.sleep_seconds == 0