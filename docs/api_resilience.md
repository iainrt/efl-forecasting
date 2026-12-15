# API Resilience and Request Management

## Purpose

The API-Football client supports reliable sequential historical data ingestion through bounded retries, request throttling, rate-limit monitoring and error classification.

## Default request policy

| Setting | Default |
|---|---:|
| Request timeout | 30 seconds |
| Maximum attempts | 4 |
| Initial exponential backoff | 2 seconds |
| Maximum exponential backoff | 60 seconds |
| Random jitter | Up to 1 second |
| Minimum request interval | 0.5 seconds |
| Rate-limit waiting period | 60 seconds |
| Daily quota reserve | 50 requests |
| Maximum permitted retry wait | 300 seconds |

All retry policy settings can be configured through environment variables.

## Retryable failures

- Connection failures and network timeouts.
- HTTP 408, 499, 500, 502, 503 and 504.
- HTTP 429 and recognised API short-term rate-limit errors.
- Invalid JSON and malformed response envelopes.
- Recognised temporary API response errors.

## Permanent failures

- Authentication and authorisation errors.
- Invalid request parameters.
- Unsupported requests and unexpected redirects.
- TLS certificate errors.
- Unrecognised API response errors.

## Daily quota management

The client monitors daily and per-minute allowance headers returned by API-Football.

The application stops making chargeable requests when the reported daily remaining allowance reaches the configured reserve.

The status endpoint is exempt from the daily quota reserve check.

A new historical ingestion run must initialise its allowance information using the status endpoint.

## Retry-After

Both numeric waiting periods and HTTP dates are supported.

The client respects longer server-requested delays. If a required retry delay exceeds the configured maximum waiting period, execution stops instead of retrying prematurely.

## Request metrics

The client records attempted HTTP requests, received responses, successful requests, retries, rate-limit responses, transport failures, failed logical requests and waiting time.

Local request metrics are separate from the account-wide allowance reported by API-Football.

## Testing

Run API-specific tests:

`uv run pytest tests/test_api_rate_limits.py tests/test_api_retry.py tests/test_api_client.py`

Tests use mocked HTTP responses and simulated waiting periods. No external API requests are consumed.

Run live diagnostics:

`uv run python -m scripts.check_api_resilience`

## Limitations

The current implementation supports sequential requests through a single API client. It does not coordinate rate limits across concurrent processes or other applications using the same API key.

Provider error-message classification is conservative and may require refinement as additional real responses are encountered.

The client does not automatically wait for the daily quota to reset.

Persistent ingestion checkpoints, atomic JSON storage and historical recovery orchestration are implemented in subsequent phases.

## References

https://www.api-football.com/documentation-v3

https://www.api-football.com/news/post/how-ratelimit-works

https://www.api-football.com/news/post/how-to-optimize-api-sports-calls-and-quota-usage