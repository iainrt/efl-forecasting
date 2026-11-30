from datetime import date

import pytest

from src.models.league import League
from src.models.season import Season
from src.models.league_season import LeagueSeason
from src.models.team_season import TeamSeason


def test_league_from_json():

    data = {
        "league": {
            "id": 42,
            "name": "League Two",
            "type": "League",
            "logo": None,
        },
        "country": {
            "name": "England",
            "code": "GB-ENG",
            "flag": None,
        },
    }

    league = League.from_json(data)

    assert league.league_id == 42
    assert league.name == "League Two"
    assert league.competition_type == "League"
    assert league.country == "England"
    assert league.country_code == "GB-ENG"


@pytest.mark.parametrize(
    "year, expected_name",
    [
        (2025, "2025/26"),
        (2026, "2026/27"),
        (1999, "1999/00"),
        (2000, "2000/01"),
    ],
)
def test_season_name(year, expected_name):

    season = Season(year=year)

    assert season.name == expected_name
    assert season.end_year == year + 1
    assert str(season) == expected_name


def test_league_season_from_json():

    data = {
        "year": 2025,
        "start": "2025-08-02",
        "end": "2026-05-25",
        "current": False,
        "coverage": {
            "standings": True,
            "odds": False,
        },
    }

    league_season = LeagueSeason.from_json(
        league_id=42,
        data=data,
    )

    assert league_season.league_id == 42
    assert league_season.season == 2025

    assert league_season.start_date == date(2025, 8, 2)
    assert league_season.end_date == date(2026, 5, 25)

    assert league_season.current is False
    assert league_season.coverage["standings"] is True
    assert league_season.coverage["odds"] is False

    assert league_season.duration_days == 296


def test_team_season_from_json():

    data = {
        "team": {
            "id": 1334,
            "name": "Bristol Rovers",
        }
    }

    team_season = TeamSeason.from_json(
        league_id=42,
        season=2025,
        data=data,
    )

    assert team_season.team_id == 1334
    assert team_season.league_id == 42
    assert team_season.season == 2025


def test_independent_coverage_defaults():

    first = LeagueSeason(
        league_id=42,
        season=2025,
        start_date=date(2025, 8, 2),
        end_date=date(2026, 5, 25),
        current=False,
    )

    second = LeagueSeason(
        league_id=42,
        season=2026,
        start_date=date(2026, 8, 1),
        end_date=date(2027, 5, 24),
        current=True,
    )

    first.coverage["standings"] = True

    assert second.coverage == {}