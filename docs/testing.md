# Testing Strategy

## Unit tests

Unit tests validate domain models, parsing, transformations, mappings, repository SQL generation, statistical calculations and ingestion validation.

Unit tests do not require PostgreSQL or external API requests.

Run:

`uv run pytest`

## Integration tests

Integration tests execute real SQL statements against an isolated PostgreSQL database.

Test database: `efl_forecasting_test`

Test database user: `efl_test_user`

The test database must never be used for permanent football data.

## Database isolation

The application and test databases use separate PostgreSQL credentials and SQLAlchemy engines.

The test engine validates the configured database and user before executing test operations.

The test database user must not have permission to connect to the application database.

Each integration test uses an externally managed transaction and SQLAlchemy savepoints.

The outer transaction is rolled back after the test.

## Database migrations

The test database uses the same Alembic migration history as the application database.

Initialise or update the test database using:

`uv run python -m scripts.setup_test_database`

Integration tests require the test database to be at the current Alembic revision.

## Running tests

Unit tests:

`uv run pytest`

Integration tests:

`uv run pytest -m integration`

All tests:

`uv run pytest -m ""`

## Integration test coverage

- Primary and foreign key enforcement.
- Database check constraints.
- Composite foreign keys.
- Repository inserts and updates.
- Idempotent upserts.
- Domain model round trips.
- Preservation of missing statistics.
- Explicit zero-value updates.
- Fixture and team queries.
- Chronological fixture filtering.
- Transaction isolation.
- Season ingestion.
- Ingestion failure recovery.
- Preservation of basic fixture data during statistical enrichment.

## External dependencies

Integration tests use synthetic football data and mocked extraction functions.

No API-Football requests are required.

Tests must not depend on previously downloaded historical JSON files.

## Future improvements

- API retry and rate-limit tests.
- Atomic JSON storage tests.
- Historical bulk ingestion tests.
- Multi-batch ingestion failure recovery.
- Cache freshness and reconciliation tests.
- Data quality audit tests.
- Forecasting and feature-engineering tests.
- GitHub Actions continuous integration using a PostgreSQL service container.