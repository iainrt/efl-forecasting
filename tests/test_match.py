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

def test_match_xg(match_data):

    match_data["statistics"] = [
        {
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "expected_goals",
                    "value": "1.24",
                }
            ],
        },
        {
            "team": {"id": 1842},
            "statistics": [
                {
                    "type": "expected_goals",
                    "value": "0.86",
                }
            ],
        },
    ]

    match = Match.from_json(match_data)

    assert match.home_xg == pytest.approx(1.24)
    assert match.away_xg == pytest.approx(0.86)


def test_match_xg_missing(match_data):

    match = Match.from_json(match_data)

    assert match.home_xg is None
    assert match.away_xg is None


def test_match_xg_reversed_order(match_data):

    match_data["statistics"] = [
        {
            "team": {"id": 1842},
            "statistics": [
                {
                    "type": "expected_goals",
                    "value": "0.86",
                }
            ],
        },
        {
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "expected_goals",
                    "value": "1.24",
                }
            ],
        },
    ]

    match = Match.from_json(match_data)

    assert match.home_xg == pytest.approx(1.24)
    assert match.away_xg == pytest.approx(0.86)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("1.24", 1.24),
        (1.24, 1.24),
        (0, 0.0),
        ("0.00", 0.0),
        (None, None),
        ("N/A", None),
        ("", None),
        (-1.0, None),
        ("NaN", None),
        ("inf", None),
        (True, None),
    ],
)
def test_extract_xg(value, expected):

    statistics = [
        {
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "expected_goals",
                    "value": value,
                }
            ],
        }
    ]

    assert Match.extract_xg(
        statistics,
        1334,
    ) == expected


def test_match_partial_xg(match_data):

    match_data["statistics"] = [
        {
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "expected_goals",
                    "value": "1.24",
                }
            ],
        }
    ]

    match = Match.from_json(match_data)

    assert match.home_xg == pytest.approx(1.24)
    assert match.away_xg is None

def test_match_composition(match_data):

    match_data["statistics"] = [
        {
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "Total Shots",
                    "value": 18,
                },
                {
                    "type": "expected_goals",
                    "value": "3.09",
                },
            ],
        },
        {
            "team": {"id": 1842},
            "statistics": [
                {
                    "type": "Total Shots",
                    "value": 6,
                },
                {
                    "type": "expected_goals",
                    "value": "1.18",
                },
            ],
        },
    ]

    match = Match.from_json(match_data)

    assert match.home_stats is not None
    assert match.away_stats is not None

    assert match.home_stats.match_id == match.match_id
    assert match.home_stats.team_id == 1334
    assert match.away_stats.team_id == 1842

    assert match.home_stats.total_shots == 18
    assert match.away_stats.total_shots == 6

    assert match.home_xg == pytest.approx(3.09)
    assert match.away_xg == pytest.approx(1.18)

    assert match.total_xg == pytest.approx(4.27)
    assert match.xg_difference == pytest.approx(1.91)

    assert match.home_goals_minus_xg == pytest.approx(
        -3.09
    )

    assert match.away_goals_minus_xg == pytest.approx(
        -0.18
    )


def test_match_missing_team_stats(match_data):

    match = Match.from_json(match_data)

    assert match.home_stats is None
    assert match.away_stats is None

    assert match.home_xg is None
    assert match.away_xg is None
    assert match.total_xg is None
    assert match.xg_difference is None


def test_match_empty_team_stats(match_data):

    match_data["statistics"] = [
        {
            "team": {"id": 1334},
            "statistics": [],
        }
    ]

    match = Match.from_json(match_data)

    assert match.home_stats is None
    assert match.away_stats is None


def test_match_nested_dictionary(match_data):

    match_data["statistics"] = [
        {
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "Total Shots",
                    "value": 18,
                }
            ],
        }
    ]

    match = Match.from_json(match_data)
    result = match.to_dict()

    assert result["home_stats"]["total_shots"] == 18
    assert result["away_stats"] is None