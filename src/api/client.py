import logging
import time

from typing import Any

import requests

from src.config import (
    API_FOOTBALL_KEY,
    API_FOOTBALL_BASE_URL,
    API_TIMEOUT,
)

from src.api.exceptions import (
    APIFootballError,
    APIPermanentError,
    APIRetryableError,
    APIRateLimitError,
    APIDailyQuotaError,
    APIRetryExhaustedError,
    APIResponseError,
    APIWaitLimitError,
)

from src.api.rate_limits import (
    RateLimitState,
    RequestMetrics,
)

from src.api.retry import (
    RetryPolicy,
    parse_retry_after,
)


logger = logging.getLogger(__name__)


RETRYABLE_STATUS_CODES = {
    408,
    499,
    500,
    502,
    503,
    504,
}


class APIFootballClient:

    def __init__(
        self,
        *,
        policy: RetryPolicy | None = None,
    ) -> None:

        self.base_url = (
            API_FOOTBALL_BASE_URL.rstrip("/")
        )

        self.session = requests.Session()

        self.session.headers.update({
            "x-apisports-key": API_FOOTBALL_KEY,
        })

        self.policy = policy or RetryPolicy()

        self.rate_limits = RateLimitState()

        self.metrics = RequestMetrics()

        self._last_request_at: float | None = None

        self._minute_blocked_until = 0.0

    def _sleep(
        self,
        seconds: float,
    ) -> None:

        if seconds <= 0:
            return

        logger.debug(
            "Waiting %.2f seconds",
            seconds,
        )

        time.sleep(seconds)

        self.metrics.sleep_seconds += seconds

    def _check_daily_quota(
        self,
        endpoint: str,
    ) -> None:

        # The status endpoint is exempt from
        # the daily request allowance.

        if endpoint == "status":
            return

        remaining = self.rate_limits.daily_remaining

        if (
            remaining is not None
            and remaining
            <= self.policy.daily_quota_reserve
        ):

            raise APIDailyQuotaError(
                f"Daily API allowance is low: "
                f"{remaining} requests remaining; "
                f"reserve is "
                f"{self.policy.daily_quota_reserve}"
            )

    def _throttle(self) -> None:

        now = time.monotonic()

        delay = max(
            0.0,
            self._minute_blocked_until - now,
        )

        if self._last_request_at is not None:

            elapsed = now - self._last_request_at

            delay = max(
                delay,
                self.policy.min_request_interval
                - elapsed,
            )

        self._sleep(delay)

    def _update_rate_limits(
        self,
        response: requests.Response,
    ) -> None:

        self.rate_limits.update(
            response.headers
        )

        minute_remaining = (
            self.rate_limits.minute_remaining
        )

        if minute_remaining == 0:

            self._minute_blocked_until = max(
                self._minute_blocked_until,
                time.monotonic()
                + self.policy.rate_limit_wait,
            )

        logger.debug(
            "API allowance: daily=%s/%s, "
            "minute=%s/%s",
            self.rate_limits.daily_remaining,
            self.rate_limits.daily_limit,
            self.rate_limits.minute_remaining,
            self.rate_limits.minute_limit,
        )

    @staticmethod
    def _extract_errors(
        response: requests.Response,
    ) -> Any:

        try:

            data = response.json()

        except ValueError:

            return None

        if not isinstance(data, dict):
            return None

        return data.get("errors")

    @staticmethod
    def _classify_api_errors(
        errors: Any,
    ) -> None:

        if not errors:
            return

        message = str(errors)

        normalised = message.lower()

        # Detect daily quota errors before
        # classifying short-term rate limits.

        daily_indicators = (
            "per day",
            "daily limit",
            "daily quota",
            "limit of requests for the day",
            "limit of requests per day",
        )

        if any(
            indicator in normalised
            for indicator in daily_indicators
        ):

            raise APIDailyQuotaError(
                f"Daily API allowance exceeded: "
                f"{message}"
            )

        if (
            "ratelimit" in normalised
            or "rate limit" in normalised
            or "per minute" in normalised
            or "too many requests" in normalised
        ):

            raise APIRateLimitError(
                f"API rate limit: {message}"
            )

        if (
            "timeout" in normalised
            or "timed out" in normalised
            or "try again later" in normalised
        ):

            raise APIRetryableError(
                f"Temporary API error: {message}"
            )

        raise APIPermanentError(
            f"API rejected the request: {message}"
        )

    def _process_response(
        self,
        response: requests.Response,
    ) -> dict:

        status = response.status_code

        if status == 429:

            if self.rate_limits.daily_remaining == 0:

                raise APIDailyQuotaError(
                    "Daily API allowance exhausted"
                )

            errors = self._extract_errors(response)

            try:

                self._classify_api_errors(errors)

            except APIDailyQuotaError:

                raise

            except APIFootballError:

                pass

            raise APIRateLimitError(
                "HTTP 429: Too many requests"
            )

        if status in RETRYABLE_STATUS_CODES:

            raise APIRetryableError(
                f"Temporary HTTP error: {status}"
            )

        if not 200 <= status < 300:

            raise APIPermanentError(
                f"HTTP request failed: {status}"
            )

        if status == 204:

            # Normalise a legitimate empty response
            # into our usual API response structure.

            return {
                "errors": [],
                "results": 0,
                "paging": {
                    "current": 1,
                    "total": 1,
                },
                "response": [],
            }

        try:

            data = response.json()

        except ValueError as exc:

            raise APIResponseError(
                "API returned invalid JSON"
            ) from exc

        if not isinstance(data, dict):

            raise APIResponseError(
                "Expected an API response object"
            )

        if "errors" not in data:

            raise APIResponseError(
                "API response has no errors field"
            )

        self._classify_api_errors(
            data["errors"]
        )

        if "response" not in data:

            raise APIResponseError(
                "API response has no response field"
            )

        return data

    def _retry_delay(
        self,
        attempt: int,
        error: APIRetryableError,
        response: requests.Response | None,
    ) -> float:

        delay = self.policy.calculate_delay(
            attempt
        )

        retry_after = None

        if response is not None:

            retry_after = parse_retry_after(
                response.headers.get("Retry-After")
            )

        if isinstance(error, APIRateLimitError):

            delay = max(
                delay,
                self.policy.rate_limit_wait,
            )

        if retry_after is not None:

            delay = max(
                delay,
                retry_after,
            )

        if delay > self.policy.max_server_wait:

            raise APIWaitLimitError(
                f"Required retry delay of "
                f"{delay:.2f}s exceeds "
                f"configured waiting limit"
            ) from error

        return delay

    def get(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> dict:

        endpoint = endpoint.strip("/")

        url = f"{self.base_url}/{endpoint}"

        try:

            return self._get_with_retries(
                endpoint,
                url,
                params,
            )

        except APIFootballError:

            self.metrics.failed_requests += 1

            raise

    def _get_with_retries(
        self,
        endpoint: str,
        url: str,
        params: dict[str, Any] | None,
    ) -> dict:

        for attempt in range(
            1,
            self.policy.max_attempts + 1,
        ):

            self._check_daily_quota(endpoint)

            self._throttle()

            response = None

            error = None

            self.metrics.attempts += 1

            self._last_request_at = (
                time.monotonic()
            )

            try:

                response = self.session.get(
                    url,
                    params=params,
                    timeout=API_TIMEOUT,
                    allow_redirects=False,
                )

                self.metrics.responses += 1

                self._update_rate_limits(
                    response
                )

                data = self._process_response(
                    response
                )

            except requests.exceptions.SSLError as exc:

                raise APIPermanentError(
                    "TLS certificate validation failed"
                ) from exc

            except (
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
            ) as exc:

                self.metrics.transport_errors += 1

                error = APIRetryableError(
                    f"Temporary network failure: "
                    f"{type(exc).__name__}"
                )

                error.__cause__ = exc

            except requests.exceptions.RequestException as exc:

                raise APIPermanentError(
                    f"Request failed: "
                    f"{type(exc).__name__}"
                ) from exc

            except APIRetryableError as exc:

                error = exc

            else:

                self.metrics.successful_requests += 1

                logger.debug(
                    "API request successful: %s",
                    endpoint,
                )

                return data

            if isinstance(error, APIRateLimitError):

                self.metrics.rate_limit_responses += 1

                self._minute_blocked_until = max(
                    self._minute_blocked_until,
                    time.monotonic()
                    + self.policy.rate_limit_wait,
                )

            self._check_daily_quota(endpoint)

            if attempt >= self.policy.max_attempts:

                raise APIRetryExhaustedError(
                    f"API request to {endpoint} "
                    f"failed after {attempt} attempts"
                ) from error

            delay = self._retry_delay(
                attempt,
                error,
                response,
            )

            logger.warning(
                "API request to %s failed "
                "(attempt %s/%s): %s. "
                "Retrying in %.2fs",
                endpoint,
                attempt,
                self.policy.max_attempts,
                error,
                delay,
            )

            self._sleep(delay)

            self.metrics.retries += 1

        raise RuntimeError(
            "Unexpected retry loop termination"
        )

    def close(self) -> None:

        self.session.close()

    def __enter__(self):

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:

        self.close()