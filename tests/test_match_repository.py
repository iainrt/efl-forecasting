from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from sqlalchemy.orm import Session

from src.models.match import Match
from src.models.team_match_stats import TeamMatchStats
from src.repositories.match import MatchRepository


def make_match():

    return Match(
        match_id=1385998,
        league_id=42,
        season=2025,
        round_name="Regular Season - 1",
        kickoff=datetime(
            2025, 8, 2, 14, 0,
            tzinfo=timezone.utc,
        ),
        status="FT",
        home_team_id=1334,
        away_team_id=1842,
        home_goals=0,
        away_goals=1,
        home_stats=TeamMatchStats(
            match_id=1385998,
            team_id=1334,
            xg=3.09,
        ),
        away_stats=TeamMatchStats(
            match_id=1385998,
            team_id=1842,
            xg=1.18,
        ),
    )


def make_repository():

    session = MagicMock(spec=Session)

    repository = MatchRepository(session)

    repository.upsert_many = MagicMock()

    repository.stats_repository.save_many = MagicMock()

    return repository, session


def test_save_match_with_statistics():

    repository, session = make_repository()

    match = make_match()

    repository.save(match)

    repository.upsert_many.assert_called_once()

    statistics = (
        repository.stats_repository
        .save_many.call_args.args[0]
    )

    assert len(statistics) == 2

    assert statistics[0].xg == 3.09
    assert statistics[1].xg == 1.18


def test_save_without_statistics():

    repository, session = make_repository()

    repository.save(
        make_match(),
        include_statistics=False,
    )

    repository.upsert_many.assert_called_once()

    repository.stats_repository.save_many.assert_not_called()


def test_save_empty_matches():

    repository, session = make_repository()

    repository.save_many([])

    repository.upsert_many.assert_not_called()

    repository.stats_repository.save_many.assert_not_called()


def test_save_invalid_statistics():

    repository, session = make_repository()

    match = make_match()

    match.home_stats.team_id = 999

    with pytest.raises(
        ValueError,
        match="incorrect team",
    ):

        repository.save(match)

    repository.upsert_many.assert_not_called()


def test_match_values_exclude_nested_statistics():

    repository, session = make_repository()

    repository.save(make_match())

    rows = (
        repository.upsert_many.call_args.args[0]
    )

    assert rows[0]["match_id"] == 1385998
    assert rows[0]["home_goals"] == 0
    assert rows[0]["away_goals"] == 1

    assert "home_stats" not in rows[0]
    assert "away_stats" not in rows[0]
    assert "home_xg" not in rows[0]


def test_missing_match():

    repository, session = make_repository()

    session.get.return_value = None

    assert repository.get_match(999) is None


def test_naive_prediction_cutoff_rejected():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="timezone-aware",
    ):

        repository.get_by_team(
            1334,
            before=datetime(2025, 8, 2),
        )

    session.scalars.assert_not_called()


def test_save_does_not_commit():

    repository, session = make_repository()

    repository.save(make_match())

    session.commit.assert_not_called()