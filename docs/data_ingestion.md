# Football Data Ingestion

## Architecture

The ingestion pipeline consists of extraction, transformation, validation, persistence and verification.

The ingestion service coordinates the existing API clients, raw JSON storage, domain models and PostgreSQL repositories.

## Sample season

League Two 2025/26:

- API league ID: 42
- Season identifier: 2025
- Expected teams: 24
- Regular-season fixtures: 552
- Playoff fixtures: 5
- Total fixtures: 557

## Commands

Load basic fixture and reference data:

`uv run python -m scripts.ingest_sample_season --basic-only`

Load the complete season with detailed statistics:

`uv run python -m scripts.ingest_sample_season`

Force fresh API downloads:

`uv run python -m scripts.ingest_sample_season --refresh`

Verify persisted data:

`uv run python -m scripts.verify_sample_season`

## Transaction management

Foundation data is committed in a single league-season transaction.

Detailed statistics are committed in batches of up to 20 fixtures.

API requests are executed outside database transactions.

Previously committed batches remain available if subsequent batches fail.

## Caching and recovery

Raw API responses are retained in the local JSON cache.

Completed historical seasons normally reuse cached data.

Detailed fixture batches use reproducible, sorted fixture identifiers.

Failed ingestion can be restarted using the same command.

There is currently no dedicated ingestion checkpoint table.

## Data integrity

Duplicate primary keys are rejected within incoming batches.

Fixtures must reference teams belonging to the requested league season.

Detailed fixture identities must match the original fixtures.

Basic fixture data and detailed statistics are persisted separately.

Missing incoming statistics do not overwrite existing non-null values.

Zero is treated as a valid statistical observation.

## Idempotency

Repeated ingestion uses PostgreSQL upserts and must not create duplicate records.

Identical cached input should produce identical persisted football data.

## Verification

Persisted fixture identities and basic fixture values are compared against the transformed raw JSON data.

Regular-season fixture counts, match outcomes and total goals are verified.

Full-season statistical coverage is calculated from PostgreSQL.

Generated reports are stored under `data/reports/` and excluded from Git.

## Future improvements

- API retry and rate-limit handling.
- Atomic raw JSON file writes.
- Ingestion run logging and checkpoint tracking.
- Current-season cache freshness.
- Provider correction and reconciliation policies.
- Historical fixture completeness auditing.
- PostgreSQL integration tests.
- Historical bulk ingestion and scheduled synchronisation.