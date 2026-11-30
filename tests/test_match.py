from datetime import datetime, timezone

import pytest

from src.models.match import Match


@pytest.fixture
def match_data():
    """Provide a sample API-Football match record."""

    return {
        "fixture": {
            "id": 1385998,
            "referee": "C. Brook",
            "date": "2025-08-02T14:00:00+00:00",
            "venue": {
                "id": None,
                "name": "Memorial Stadium",
            },
            "status": {
                "short": "FT",
            },
        },
        "league": {
            "id": 42,
            "season": 2025,
            "round": "Regular Season - 1",
        },
        "teams": {
            "home": {"id": 1334},
            "away": {"id": 1842},
        },
        "goals": {
            "home": 0,
            "away": 1,
        },
        "score": {
            "halftime": {"home": 0, "away": 0},
            "fulltime": {"home": 0, "away": 1},
            "extratime": {"home": None, "away": None},
            "penalty": {"home": None, "away": None},
        },
    }


def test_match_from_json(match_data):

    match = Match.from_json(match_data)

    assert match.match_id == 1385998
    assert match.league_id == 42
    assert match.season == 2025
    assert match.home_team_id == 1334
    assert match.away_team_id == 1842
    assert match.home_goals == 0
    assert match.away_goals == 1
    assert match.venue_id is None

    assert match.kickoff == datetime(
        2025, 8, 2, 14, 0, tzinfo=timezone.utc
    )


def test_regular_season(match_data):

    match = Match.from_json(match_data)

    assert match.is_regular_season is True
    assert match.round_number == 1


def test_match_result(match_data):

    match = Match.from_json(match_data)

    assert match.is_finished is True
    assert match.has_result is True
    assert match.result == "A"
    assert match.total_goals == 1
    assert match.goal_difference == -1
    assert match.home_points == 0
    assert match.away_points == 3
    assert match.both_teams_scored is False


def test_unplayed_match(match_data):

    match_data["fixture"]["status"]["short"] = "NS"
    match_data["goals"]["home"] = None
    match_data["goals"]["away"] = None

    match = Match.from_json(match_data)

    assert match.is_finished is False
    assert match.has_result is False
    assert match.result is None
    assert match.total_goals is None
    assert match.home_points is None
    assert match.away_points is None
    assert match.both_teams_scored is None


def test_playoff_match(match_data):

    match_data["league"]["round"] = "Semi-finals"

    match = Match.from_json(match_data)

    assert match.is_regular_season is False
    assert match.round_number is None
    assert match.home_points is None
    assert match.away_points is None


@pytest.mark.parametrize(
    "home, away, result, home_points, away_points",
    [
        (2, 0, "H", 3, 0),
        (1, 1, "D", 1, 1),
        (0, 2, "A", 0, 3),
        (0, 0, "D", 1, 1),
    ],
)
def test_points(
    match_data,
    home,
    away,
    result,
    home_points,
    away_points,
):

    match_data["goals"]["home"] = home
    match_data["goals"]["away"] = away

    match = Match.from_json(match_data)

    assert match.result == result
    assert match.home_points == home_points
    assert match.away_points == away_points