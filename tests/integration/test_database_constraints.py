from datetime import date

import pytest

from sqlalchemy.exc import IntegrityError

from src.models.league_season import LeagueSeason
from src.models.team import Team
from src.models.team_season import TeamSeason

from src.repositories import (
    LeagueSeasonRepository,
    MatchRepository,
    TeamRepository,
    TeamMatchStatsRepository,
    TeamSeasonRepository,
)

from tests.integration.helpers import (
    LEAGUE_ID,
    SEASON,
    HOME_TEAM_ID,
    make_match,
)


pytestmark = pytest.mark.integration


def test_invalid_founded_year(db_session):

    team = Team(
        team_id=999001,
        name="Invalid Team",
        country="England",
        national=False,
        founded=-1,
    )

    with pytest.raises(IntegrityError):

        TeamRepository(db_session).save(team)


def test_unknown_league_season(seeded_session):

    membership = TeamSeason(
        team_id=HOME_TEAM_ID,
        league_id=999999,
        season=SEASON,
    )

    with pytest.raises(IntegrityError):

        TeamSeasonRepository(
            seeded_session
        ).save(membership)


def test_unknown_team_membership(seeded_session):

    membership = TeamSeason(
        team_id=999999,
        league_id=LEAGUE_ID,
        season=SEASON,
    )

    with pytest.raises(IntegrityError):

        TeamSeasonRepository(
            seeded_session
        ).save(membership)


def test_invalid_season_dates(seeded_session):

    league_season = LeagueSeason(
        league_id=LEAGUE_ID,
        season=SEASON,
        start_date=date(2026, 5, 1),
        end_date=date(2025, 8, 1),
        current=False,
    )

    with pytest.raises(IntegrityError):

        LeagueSeasonRepository(
            seeded_session
        ).save(league_season)


def test_identical_match_teams(seeded_session):

    match = make_match()

    match.away_team_id = match.home_team_id

    with pytest.raises(IntegrityError):

        MatchRepository(seeded_session).save(
            match,
            include_statistics=False,
        )


def test_unknown_match_team(seeded_session):

    match = make_match()

    match.away_team_id = 999999

    with pytest.raises(IntegrityError):

        MatchRepository(seeded_session).save(
            match,
            include_statistics=False,
        )


def test_negative_match_goals(seeded_session):

    match = make_match()

    match.home_goals = -1

    with pytest.raises(IntegrityError):

        MatchRepository(seeded_session).save(
            match,
            include_statistics=False,
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("possession", -1),
        ("possession", 101),
        ("pass_accuracy", 101),
        ("xg", -0.5),
        ("total_shots", -1),
    ],
)
def test_invalid_statistics(
    seeded_session,
    field,
    value,
):

    match = make_match()

    MatchRepository(seeded_session).save(match)

    setattr(match.home_stats, field, value)

    with pytest.raises(IntegrityError):

        TeamMatchStatsRepository(
            seeded_session
        ).save(match.home_stats)


def test_accurate_passes_exceed_total(
    seeded_session,
):

    match = make_match()

    MatchRepository(seeded_session).save(match)

    match.home_stats.total_passes = 100

    match.home_stats.accurate_passes = 101

    with pytest.raises(IntegrityError):

        TeamMatchStatsRepository(
            seeded_session
        ).save(match.home_stats)


def test_negative_goals_prevented_allowed(
    seeded_session,
):

    match = make_match()

    match.home_stats.goals_prevented = -1.25

    repository = MatchRepository(
        seeded_session
    )

    repository.save(match)

    restored = repository.get_match(
        match.match_id
    )

    assert (
        restored.home_stats.goals_prevented
        == -1.25
    )