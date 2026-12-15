class APIFootballError(Exception):
    """Base exception for API-Football failures."""


class APIPermanentError(APIFootballError):
    """A request failure that should not be retried."""


class APIRetryableError(APIFootballError):
    """A temporary request failure."""


class APIRateLimitError(APIRetryableError):
    """The API short-term request limit was reached."""


class APIDailyQuotaError(APIFootballError):
    """The daily request allowance is exhausted or low."""


class APIRetryExhaustedError(APIFootballError):
    """All permitted request attempts have failed."""


class APIResponseError(APIRetryableError):
    """The API returned an invalid response."""


class APIWaitLimitError(APIFootballError):
    """The required waiting time exceeds our policy."""