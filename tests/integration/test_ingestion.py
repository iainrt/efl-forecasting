from unittest.mock import MagicMock

import pytest

from sqlalchemy.orm import Session, sessionmaker

from src.api.client import APIFootballClient

from src.ingestion import season as ingestion

from src.repositories import (
    MatchRepository,
    TeamRepository,
    TeamMatchStatsRepository,
)

from tests.integration.helpers import (
    LEAGUE_ID,
    SEASON,
    MATCH_ID,
    make_api_response,
    make_league_response,
    make_team_response,
    make_fixture_json,
)


pytestmark = pytest.mark.integration


@pytest.fixture
def ingestion_environment(
    test_engine,
    monkeypatch,
):

    with test_engine.connect() as connection:

        transaction = connection.begin()

        factory = sessionmaker(
            bind=connection,
            class_=Session,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        client = MagicMock(
            spec=APIFootballClient
        )

        monkeypatch.setattr(
            ingestion,
            "extract_league",
            MagicMock(
                return_value=make_league_response()
            ),
        )

        monkeypatch.setattr(
            ingestion,
            "extract_teams",
            MagicMock(
                return_value=make_team_response()
            ),
        )

        monkeypatch.setattr(
            ingestion,
            "extract_matches",
            MagicMock(
                return_value=make_api_response([
                    make_fixture_json()
                ])
            ),
        )

        detail_loader = MagicMock(
            return_value=[
                make_fixture_json(
                    include_statistics=True
                )
            ]
        )

        monkeypatch.setattr(
            ingestion,
            "get_cached_match_details",
            detail_loader,
        )

        service = ingestion.SeasonIngestionService(
            client,
            session_factory=factory,
        )

        try:

            yield service, factory, detail_loader, client

        finally:

            if transaction.is_active:

                transaction.rollback()


def test_basic_ingestion(ingestion_environment):

    service, factory, detail_loader, client = (
        ingestion_environment
    )

    result = service.ingest(
        LEAGUE_ID,
        SEASON,
        include_statistics=False,
    )

    assert result.teams == 2

    assert result.fixtures == 1

    assert result.completed_fixtures == 1

    with factory() as session:

        assert TeamRepository(session).count() == 2

        assert MatchRepository(session).count() == 1

        assert TeamMatchStatsRepository(
            session
        ).count() == 0

    detail_loader.assert_not_called()

    client.get.assert_not_called()


def test_full_ingestion(ingestion_environment):

    service, factory, detail_loader, client = (
        ingestion_environment
    )

    result = service.ingest(
        LEAGUE_ID,
        SEASON,
    )

    assert result.fixtures == 1

    assert result.detail_batches_processed == 1

    assert result.detailed_fixtures_processed == 1

    assert result.statistics_records_processed == 2

    assert result.fixtures_with_both_team_xg == 1

    with factory() as session:

        match = MatchRepository(session).get_match(
            MATCH_ID
        )

        assert match.home_goals == 2

        assert match.home_xg == 1.85

        assert match.away_xg == 0.95

    client.get.assert_not_called()


def test_ingestion_idempotency(ingestion_environment):

    service, factory, _, _ = ingestion_environment

    service.ingest(LEAGUE_ID, SEASON)

    service.ingest(LEAGUE_ID, SEASON)

    with factory() as session:

        assert TeamRepository(session).count() == 2

        assert MatchRepository(session).count() == 1

        assert TeamMatchStatsRepository(
            session
        ).count() == 2


def test_detail_failure_preserves_foundation(
    ingestion_environment,
):

    service, factory, detail_loader, _ = (
        ingestion_environment
    )

    detail_loader.side_effect = RuntimeError(
        "Simulated API failure"
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated API failure",
    ):

        service.ingest(LEAGUE_ID, SEASON)

    with factory() as session:

        assert TeamRepository(session).count() == 2

        assert MatchRepository(session).count() == 1

        assert TeamMatchStatsRepository(
            session
        ).count() == 0


def test_ingestion_recovery(ingestion_environment):

    service, factory, detail_loader, _ = (
        ingestion_environment
    )

    detail_loader.side_effect = RuntimeError(
        "Simulated API failure"
    )

    with pytest.raises(RuntimeError):

        service.ingest(LEAGUE_ID, SEASON)

    detail_loader.side_effect = None

    service.ingest(LEAGUE_ID, SEASON)

    with factory() as session:

        assert MatchRepository(session).count() == 1

        assert TeamMatchStatsRepository(
            session
        ).count() == 2


def test_invalid_foundation_rolls_back(
    ingestion_environment,
    monkeypatch,
):

    service, factory, _, _ = ingestion_environment

    invalid_fixture = make_fixture_json()

    invalid_fixture["goals"]["home"] = -1

    monkeypatch.setattr(
        ingestion,
        "extract_matches",
        MagicMock(
            return_value=make_api_response([
                invalid_fixture
            ])
        ),
    )

    from sqlalchemy.exc import IntegrityError

    with pytest.raises(IntegrityError):

        service.ingest(
            LEAGUE_ID,
            SEASON,
            include_statistics=False,
        )

    with factory() as session:

        assert TeamRepository(session).count() == 0

        assert MatchRepository(session).count() == 0


def test_enrichment_does_not_overwrite_result(
    ingestion_environment,
):

    service, factory, detail_loader, _ = (
        ingestion_environment
    )

    stale_fixture = make_fixture_json(
        include_statistics=True
    )

    stale_fixture["goals"]["home"] = 0

    detail_loader.return_value = [
        stale_fixture
    ]

    service.ingest(LEAGUE_ID, SEASON)

    with factory() as session:

        match = MatchRepository(session).get_match(
            MATCH_ID
        )

        assert match.home_goals == 2

        assert match.home_xg == 1.85