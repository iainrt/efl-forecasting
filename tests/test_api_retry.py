from datetime import (
    datetime,
    timedelta,
    timezone,
)

from email.utils import format_datetime

import pytest

from src.api.retry import (
    RetryPolicy,
    parse_retry_after,
)


@pytest.mark.parametrize(
    "attempt,expected",
    [
        (1, 2),
        (2, 4),
        (3, 8),
        (4, 16),
        (5, 32),
        (6, 60),
        (7, 60),
    ],
)
def test_exponential_backoff(
    attempt,
    expected,
):

    policy = RetryPolicy(
        base_delay=2,
        max_delay=60,
        jitter=0,
    )

    assert (
        policy.calculate_delay(attempt)
        == expected
    )


def test_jitter_range():

    policy = RetryPolicy(
        base_delay=2,
        jitter=1,
    )

    delay = policy.calculate_delay(1)

    assert 2 <= delay <= 3


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_attempts": 0},
        {"base_delay": -1},
        {"max_delay": -1},
        {"jitter": -1},
        {"min_request_interval": -1},
        {"daily_quota_reserve": -1},
        {"rate_limit_wait": -1},
        {"max_server_wait": -1},
        {"base_delay": float("nan")},
        {"base_delay": 100, "max_delay": 10},
    ],
)
def test_invalid_policy(kwargs):

    with pytest.raises(ValueError):

        RetryPolicy(**kwargs)


def test_invalid_attempt():

    with pytest.raises(ValueError):

        RetryPolicy().calculate_delay(0)


@pytest.mark.parametrize(
    "value,expected",
    [
        ("30", 30.0),
        ("2.5", 2.5),
        ("0", 0.0),
        ("-10", 0.0),
        ("invalid", None),
        ("nan", None),
        ("inf", None),
        ("", None),
        (None, None),
    ],
)
def test_retry_after_seconds(
    value,
    expected,
):

    assert parse_retry_after(value) == expected


def test_retry_after_http_date():

    future = (
        datetime.now(timezone.utc)
        + timedelta(seconds=120)
    )

    value = format_datetime(
        future,
        usegmt=True,
    )

    delay = parse_retry_after(value)

    assert 115 <= delay <= 120


def test_retry_after_past_date():

    past = (
        datetime.now(timezone.utc)
        - timedelta(seconds=60)
    )

    value = format_datetime(
        past,
        usegmt=True,
    )

    assert parse_retry_after(value) == 0