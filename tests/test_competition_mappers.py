from datetime import date

import pytest

from src.database.mappers import (
    league as league_mapper,
    season as season_mapper,
    league_season as league_season_mapper,
    team_season as team_season_mapper,
)
from src.models.league import League
from src.models.season import Season
from src.models.league_season import LeagueSeason
from src.models.team_season import TeamSeason


@pytest.mark.parametrize(
    "mapper, original",
    [
        (
            league_mapper,
            League(
                league_id=42,
                name="League Two",
                competition_type="League",
                country="England",
                country_code="GB-ENG",
                logo=None,
                flag=None,
            ),
        ),
        (
            season_mapper,
            Season(year=2025),
        ),
        (
            league_season_mapper,
            LeagueSeason(
                league_id=42,
                season=2025,
                start_date=date(2025, 8, 2),
                end_date=date(2026, 5, 25),
                current=False,
                coverage={
                    "fixtures": {
                        "events": True,
                    }
                },
            ),
        ),
        (
            team_season_mapper,
            TeamSeason(
                team_id=1334,
                league_id=42,
                season=2025,
            ),
        ),
    ],
)
def test_competition_round_trip(mapper, original):

    record = mapper.to_record(original)
    restored = mapper.to_domain(record)

    assert restored == original
    assert restored is not original


def make_league_season():

    return LeagueSeason(
        league_id=42,
        season=2025,
        start_date=date(2025, 8, 2),
        end_date=date(2026, 5, 25),
        current=False,
        coverage={
            "fixtures": {
                "events": True,
            }
        },
    )


def test_coverage_domain_to_record_independent():

    original = make_league_season()

    record = league_season_mapper.to_record(original)

    record.coverage["fixtures"]["events"] = False

    assert original.coverage["fixtures"]["events"] is True


def test_coverage_record_to_domain_independent():

    original = make_league_season()

    record = league_season_mapper.to_record(original)

    restored = league_season_mapper.to_domain(record)

    restored.coverage["fixtures"]["events"] = False

    assert record.coverage["fixtures"]["events"] is True