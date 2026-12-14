from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from src.models.league import League
from src.models.league_season import LeagueSeason
from src.models.match import Match
from src.models.season import Season
from src.models.team import Team
from src.models.team_match_stats import TeamMatchStats
from src.models.team_season import TeamSeason

from src.repositories import (
    LeagueRepository,
    LeagueSeasonRepository,
    SeasonRepository,
    TeamRepository,
    TeamSeasonRepository,
)


LEAGUE_ID = 900001
SEASON = 2025

HOME_TEAM_ID = 900101
AWAY_TEAM_ID = 900102

MATCH_ID = 90000101


def make_teams() -> list[Team]:

    return [
        Team(
            team_id=HOME_TEAM_ID,
            name="Test United",
            country="England",
            national=False,
        ),
        Team(
            team_id=AWAY_TEAM_ID,
            name="Test City",
            country="England",
            national=False,
        ),
    ]


def make_match() -> Match:

    return Match(
        match_id=MATCH_ID,
        league_id=LEAGUE_ID,
        season=SEASON,
        round_name="Regular Season - 1",
        kickoff=datetime(
            2025, 8, 2, 14, 0,
            tzinfo=timezone.utc,
        ),
        status="FT",
        home_team_id=HOME_TEAM_ID,
        away_team_id=AWAY_TEAM_ID,
        home_goals=2,
        away_goals=1,
        home_ht_goals=1,
        away_ht_goals=0,
        home_ft_goals=2,
        away_ft_goals=1,
        home_stats=TeamMatchStats(
            match_id=MATCH_ID,
            team_id=HOME_TEAM_ID,
            total_shots=12,
            shots_on_target=5,
            possession=55.0,
            xg=1.85,
        ),
        away_stats=TeamMatchStats(
            match_id=MATCH_ID,
            team_id=AWAY_TEAM_ID,
            total_shots=8,
            shots_on_target=3,
            possession=45.0,
            xg=0.95,
        ),
    )


def seed_reference_data(
    session: Session,
) -> None:

    LeagueRepository(session).save(
        League(
            league_id=LEAGUE_ID,
            name="Test League",
            competition_type="League",
            country="England",
        )
    )

    SeasonRepository(session).save(
        Season(year=SEASON)
    )

    LeagueSeasonRepository(session).save(
        LeagueSeason(
            league_id=LEAGUE_ID,
            season=SEASON,
            start_date=date(2025, 8, 1),
            end_date=date(2026, 5, 31),
            current=False,
        )
    )

    teams = make_teams()

    TeamRepository(session).save_many(
        teams
    )

    TeamSeasonRepository(session).save_many(
        TeamSeason(
            team_id=team.team_id,
            league_id=LEAGUE_ID,
            season=SEASON,
        )
        for team in teams
    )

def make_api_response(records: list[dict]) -> dict:

    return {
        "errors": [],
        "results": len(records),
        "paging": {
            "current": 1,
            "total": 1,
        },
        "response": records,
    }


def make_league_response() -> dict:

    return make_api_response([
        {
            "league": {
                "id": LEAGUE_ID,
                "name": "Test League",
                "type": "League",
                "logo": None,
            },
            "country": {
                "name": "England",
                "code": "GB-ENG",
                "flag": None,
            },
            "seasons": [
                {
                    "year": SEASON,
                    "start": "2025-08-01",
                    "end": "2026-05-31",
                    "current": False,
                    "coverage": {},
                }
            ],
        }
    ])


def make_team_response() -> dict:

    return make_api_response([
        {
            "team": {
                "id": team.team_id,
                "name": team.name,
                "country": team.country,
                "national": team.national,
                "code": None,
                "founded": None,
                "logo": None,
            },
            "venue": {},
        }
        for team in make_teams()
    ])


def make_fixture_json(
    *,
    include_statistics: bool = False,
) -> dict:

    fixture = {
        "fixture": {
            "id": MATCH_ID,
            "date": "2025-08-02T14:00:00+00:00",
            "referee": None,
            "venue": {
                "id": None,
                "name": None,
            },
            "status": {
                "short": "FT",
            },
        },
        "league": {
            "id": LEAGUE_ID,
            "season": SEASON,
            "round": "Regular Season - 1",
        },
        "teams": {
            "home": {
                "id": HOME_TEAM_ID,
            },
            "away": {
                "id": AWAY_TEAM_ID,
            },
        },
        "goals": {
            "home": 2,
            "away": 1,
        },
        "score": {
            "halftime": {
                "home": 1,
                "away": 0,
            },
            "fulltime": {
                "home": 2,
                "away": 1,
            },
            "extratime": {
                "home": None,
                "away": None,
            },
            "penalty": {
                "home": None,
                "away": None,
            },
        },
    }

    if include_statistics:

        fixture["statistics"] = [
            {
                "team": {
                    "id": HOME_TEAM_ID,
                },
                "statistics": [
                    {
                        "type": "Total Shots",
                        "value": 12,
                    },
                    {
                        "type": "expected_goals",
                        "value": "1.85",
                    },
                ],
            },
            {
                "team": {
                    "id": AWAY_TEAM_ID,
                },
                "statistics": [
                    {
                        "type": "Total Shots",
                        "value": 8,
                    },
                    {
                        "type": "expected_goals",
                        "value": "0.95",
                    },
                ],
            },
        ]

    return fixture