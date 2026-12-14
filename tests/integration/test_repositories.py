from dataclasses import replace
from datetime import timedelta

import pytest

from src.repositories import (
    LeagueRepository,
    LeagueSeasonRepository,
    MatchRepository,
    SeasonRepository,
    TeamRepository,
    TeamMatchStatsRepository,
    TeamSeasonRepository,
)

from tests.integration.helpers import (
    LEAGUE_ID,
    SEASON,
    HOME_TEAM_ID,
    make_match,
    make_teams,
    seed_reference_data,
)


pytestmark = pytest.mark.integration


def test_reference_data_counts(seeded_session):

    assert LeagueRepository(seeded_session).count() == 1

    assert SeasonRepository(seeded_session).count() == 1

    assert LeagueSeasonRepository(
        seeded_session
    ).count() == 1

    assert TeamRepository(seeded_session).count() == 2

    assert TeamSeasonRepository(
        seeded_session
    ).count() == 2


def test_reference_data_idempotency(seeded_session):

    seed_reference_data(seeded_session)

    assert TeamRepository(seeded_session).count() == 2

    assert TeamSeasonRepository(
        seeded_session
    ).count() == 2

    assert LeagueSeasonRepository(
        seeded_session
    ).count() == 1


def test_team_round_trip(seeded_session):

    repository = TeamRepository(seeded_session)

    original = make_teams()[0]

    restored = repository.get_team(
        original.team_id
    )

    assert restored == original


def test_team_upsert(seeded_session):

    repository = TeamRepository(seeded_session)

    team = make_teams()[0]

    team.name = "Renamed Test United"

    repository.save(team)

    restored = repository.get_team(
        team.team_id
    )

    assert restored.name == team.name

    assert repository.count() == 2


def test_team_name_search(seeded_session):

    repository = TeamRepository(seeded_session)

    teams = repository.search_by_name(
        "united"
    )

    assert len(teams) == 1

    assert teams[0].team_id == HOME_TEAM_ID


def test_league_season_team_join(seeded_session):

    teams = TeamSeasonRepository(
        seeded_session
    ).get_teams(
        LEAGUE_ID,
        SEASON,
    )

    assert len(teams) == 2

    assert [team.name for team in teams] == [
        "Test City",
        "Test United",
    ]


def test_match_round_trip(seeded_session):

    repository = MatchRepository(seeded_session)

    original = make_match()

    repository.save(original)

    restored = repository.get_match(
        original.match_id
    )

    assert restored == original

    assert restored.home_xg == 1.85

    assert restored.away_xg == 0.95

    assert restored.result == "H"


def test_match_idempotency(seeded_session):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    repository.save(match)

    assert repository.count() == 1

    assert TeamMatchStatsRepository(
        seeded_session
    ).count() == 2


def test_match_result_update(seeded_session):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    match.home_goals = 3

    match.home_ft_goals = 3

    repository.save(match)

    restored = repository.get_match(
        match.match_id
    )

    assert restored.home_goals == 3

    assert repository.count() == 1


def test_basic_refresh_preserves_statistics(
    seeded_session,
):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    basic_match = replace(
        match,
        home_stats=None,
        away_stats=None,
    )

    repository.save(
        basic_match,
        include_statistics=False,
    )

    restored = repository.get_match(
        match.match_id
    )

    assert restored == match


def test_null_statistics_preserved(seeded_session):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    match.home_stats.xg = None

    repository.save(match)

    restored = repository.get_match(
        match.match_id
    )

    assert restored.home_xg == 1.85


def test_zero_statistics_overwrite(seeded_session):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    match.home_stats.xg = 0.0

    repository.save(match)

    restored = repository.get_match(
        match.match_id
    )

    assert restored.home_xg == 0.0


def test_missing_statistics_remain_null(
    seeded_session,
):

    repository = MatchRepository(seeded_session)

    match = make_match()

    match.home_stats.xg = None

    repository.save(match)

    restored = repository.get_match(
        match.match_id
    )

    assert restored.home_xg is None


def test_retrieve_without_statistics(seeded_session):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    restored = repository.get_match(
        match.match_id,
        include_statistics=False,
    )

    assert restored.home_stats is None

    assert restored.away_stats is None

    assert restored.home_goals == 2


def test_finished_fixture_filter(seeded_session):

    repository = MatchRepository(seeded_session)

    completed = make_match()

    upcoming = replace(
        completed,
        match_id=completed.match_id + 1,
        kickoff=completed.kickoff + timedelta(days=7),
        status="NS",
        home_goals=None,
        away_goals=None,
        home_ht_goals=None,
        away_ht_goals=None,
        home_ft_goals=None,
        away_ft_goals=None,
        home_stats=None,
        away_stats=None,
    )

    repository.save_many(
        [completed, upcoming]
    )

    matches = repository.get_by_league_season(
        LEAGUE_ID,
        SEASON,
        finished_only=True,
        include_statistics=True,
    )

    assert matches == [completed]


def test_regular_season_filter(seeded_session):

    repository = MatchRepository(seeded_session)

    regular = make_match()

    playoff = replace(
        regular,
        match_id=regular.match_id + 1,
        round_name="Semi-finals",
        home_stats=None,
        away_stats=None,
    )

    repository.save_many(
        [regular, playoff]
    )

    matches = repository.get_by_league_season(
        LEAGUE_ID,
        SEASON,
        regular_season_only=True,
        include_statistics=True,
    )

    assert matches == [regular]


def test_prediction_cutoff(seeded_session):

    repository = MatchRepository(seeded_session)

    match = make_match()

    repository.save(match)

    matches = repository.get_by_team(
        HOME_TEAM_ID,
        before=match.kickoff,
    )

    assert matches == []

    matches = repository.get_by_team(
        HOME_TEAM_ID,
        before=match.kickoff + timedelta(seconds=1),
        include_statistics=True,
    )

    assert matches == [match]


def test_session_commit_supported(seeded_session):

    repository = MatchRepository(seeded_session)

    repository.save(make_match())

    seeded_session.commit()

    assert repository.count() == 1