from unittest.mock import MagicMock

import pytest
import requests

from requests.structures import (
    CaseInsensitiveDict,
)

from src.api.client import APIFootballClient

from src.api.exceptions import (
    APIPermanentError,
    APIDailyQuotaError,
    APIRetryExhaustedError,
    APIWaitLimitError,
)

from src.api.retry import RetryPolicy


def make_response(
    status=200,
    *,
    data=None,
    headers=None,
):

    response = MagicMock(
        spec=requests.Response
    )

    response.status_code = status

    response.headers = CaseInsensitiveDict(
        headers or {}
    )

    if data is None:

        data = {
            "errors": [],
            "results": 1,
            "paging": {
                "current": 1,
                "total": 1,
            },
            "response": [
                {"id": 42}
            ],
        }

    response.json.return_value = data

    return response


@pytest.fixture
def client(monkeypatch):

    policy = RetryPolicy(
        max_attempts=4,
        base_delay=2,
        max_delay=60,
        jitter=0,
        min_request_interval=0,
        rate_limit_wait=0,
        daily_quota_reserve=50,
        max_server_wait=300,
    )

    api = APIFootballClient(
        policy=policy
    )

    monkeypatch.setattr(
        api.session,
        "get",
        MagicMock(),
    )

    monkeypatch.setattr(
        api,
        "_sleep",
        MagicMock(),
    )

    yield api

    api.close()


def test_successful_request(client):

    response = make_response()

    client.session.get.return_value = response

    result = client.get("leagues")

    assert result == response.json.return_value

    assert client.metrics.attempts == 1

    assert client.metrics.responses == 1

    assert client.metrics.successful_requests == 1

    assert client.metrics.retries == 0


def test_request_parameters(client):

    client.session.get.return_value = (
        make_response()
    )

    client.get(
        "fixtures",
        params={"league": 42},
    )

    args, kwargs = (
        client.session.get.call_args
    )

    assert args[0].endswith("/fixtures")

    assert kwargs["params"] == {
        "league": 42
    }

    assert kwargs["allow_redirects"] is False


@pytest.mark.parametrize(
    "status",
    [400, 401, 403, 404, 301],
)
def test_permanent_http_errors(
    client,
    status,
):

    client.session.get.return_value = (
        make_response(status)
    )

    with pytest.raises(APIPermanentError):

        client.get("fixtures")

    assert client.metrics.attempts == 1

    assert client.metrics.retries == 0

    assert client.metrics.failed_requests == 1


@pytest.mark.parametrize(
    "status",
    [408, 499, 500, 502, 503, 504],
)
def test_retryable_http_errors(
    client,
    status,
):

    client.session.get.side_effect = [
        make_response(status),
        make_response(),
    ]

    client.get("fixtures")

    assert client.metrics.attempts == 2

    assert client.metrics.retries == 1

    assert client.metrics.successful_requests == 1

    client._sleep.assert_any_call(2)


@pytest.mark.parametrize(
    "error",
    [
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
    ],
)
def test_network_failure_recovery(
    client,
    error,
):

    client.session.get.side_effect = [
        error("Simulated failure"),
        make_response(),
    ]

    client.get("fixtures")

    assert client.metrics.attempts == 2

    assert client.metrics.transport_errors == 1

    assert client.metrics.retries == 1


def test_tls_failure_not_retried(client):

    client.session.get.side_effect = (
        requests.exceptions.SSLError(
            "Invalid certificate"
        )
    )

    with pytest.raises(APIPermanentError):

        client.get("fixtures")

    assert client.metrics.attempts == 1


def test_retry_exhaustion(client):

    client.session.get.return_value = (
        make_response(503)
    )

    with pytest.raises(APIRetryExhaustedError):

        client.get("fixtures")

    assert client.metrics.attempts == 4

    assert client.metrics.retries == 3

    assert client.metrics.failed_requests == 1

    client._sleep.assert_any_call(2)

    client._sleep.assert_any_call(4)

    client._sleep.assert_any_call(8)


def test_http_rate_limit(client):

    client.session.get.side_effect = [
        make_response(
            429,
            headers={"Retry-After": "30"},
        ),
        make_response(),
    ]

    client.get("fixtures")

    assert client.metrics.rate_limit_responses == 1

    assert client.metrics.retries == 1

    client._sleep.assert_any_call(30)


def test_api_rate_limit_error(client):

    client.session.get.side_effect = [
        make_response(
            data={
                "errors": {
                    "rateLimit":
                        "Too many requests per minute"
                },
                "response": [],
            }
        ),
        make_response(),
    ]

    client.get("fixtures")

    assert client.metrics.rate_limit_responses == 1

    assert client.metrics.retries == 1


def test_daily_quota_protection(client):

    client.rate_limits.daily_remaining = 50

    with pytest.raises(APIDailyQuotaError):

        client.get("fixtures")

    client.session.get.assert_not_called()

    assert client.metrics.attempts == 0


def test_daily_quota_error_response(client):

    client.session.get.return_value = (
        make_response(
            data={
                "errors": {
                    "requests":
                        "Daily quota exceeded"
                },
                "response": [],
            }
        )
    )

    with pytest.raises(APIDailyQuotaError):

        client.get("fixtures")

    assert client.metrics.attempts == 1

    assert client.metrics.retries == 0


def test_http_429_daily_quota(client):

    client.session.get.return_value = (
        make_response(
            429,
            headers={
                "x-ratelimit-requests-remaining":
                    "0",
            },
        )
    )

    with pytest.raises(APIDailyQuotaError):

        client.get("fixtures")

    assert client.metrics.attempts == 1


def test_quota_updated_from_response(client):

    client.session.get.return_value = (
        make_response(
            headers={
                "x-ratelimit-requests-limit":
                    "7500",

                "x-ratelimit-requests-remaining":
                    "50",
            },
        )
    )

    client.get("fixtures")

    assert client.rate_limits.daily_remaining == 50

    with pytest.raises(APIDailyQuotaError):

        client.get("fixtures")

    assert client.session.get.call_count == 1


def test_status_exempt_from_daily_reserve(client):

    client.rate_limits.daily_remaining = 0

    client.session.get.return_value = (
        make_response()
    )

    client.get("status")

    assert client.metrics.attempts == 1


def test_invalid_parameters_not_retried(client):

    client.session.get.return_value = (
        make_response(
            data={
                "errors": {
                    "league": "Invalid league ID",
                },
                "response": [],
            },
        )
    )

    with pytest.raises(APIPermanentError):

        client.get("fixtures")

    assert client.metrics.attempts == 1


def test_invalid_json_retried(client):

    invalid = make_response()

    invalid.json.side_effect = ValueError(
        "Invalid JSON"
    )

    client.session.get.side_effect = [
        invalid,
        make_response(),
    ]

    client.get("fixtures")

    assert client.metrics.attempts == 2

    assert client.metrics.retries == 1


def test_missing_response_field(client):

    client.session.get.side_effect = [
        make_response(
            data={"errors": []}
        ),
        make_response(),
    ]

    client.get("fixtures")

    assert client.metrics.retries == 1


def test_valid_empty_response(client):

    client.session.get.return_value = (
        make_response(
            data={
                "errors": [],
                "results": 0,
                "response": [],
            }
        )
    )

    data = client.get("fixtures")

    assert data["response"] == []

    assert client.metrics.retries == 0


def test_http_204_empty_response(client):

    client.session.get.return_value = (
        make_response(204)
    )

    data = client.get("fixtures")

    assert data["results"] == 0

    assert data["response"] == []


def test_excessive_retry_after(client):

    client.session.get.return_value = (
        make_response(
            429,
            headers={
                "Retry-After": "3600",
            },
        )
    )

    with pytest.raises(APIWaitLimitError):

        client.get("fixtures")

    assert client.metrics.attempts == 1


def test_context_manager_closes_session(client):

    client.session.close = MagicMock()

    with client as api:

        assert api is client

    client.session.close.assert_called_once()


def test_throttle(client, monkeypatch):

    client.policy = RetryPolicy(
        min_request_interval=0.5,
    )

    client._last_request_at = 100.0

    monkeypatch.setattr(
        "src.api.client.time.monotonic",
        lambda: 100.2,
    )

    client._throttle()

    delay = client._sleep.call_args.args[0]

    assert delay == pytest.approx(0.3)


def test_minute_limit_wait(client, monkeypatch):

    client.policy = RetryPolicy(
        rate_limit_wait=60,
    )

    monkeypatch.setattr(
        "src.api.client.time.monotonic",
        lambda: 100.0,
    )

    response = make_response(
        headers={
            "X-RateLimit-Remaining": "0",
        }
    )

    client._update_rate_limits(response)

    client._throttle()

    client._sleep.assert_called_with(60.0)