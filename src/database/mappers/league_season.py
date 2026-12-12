from copy import deepcopy

from src.database.models.league_season import (
    LeagueSeasonRecord,
)
from src.models.league_season import LeagueSeason


def to_record(
    league_season: LeagueSeason,
) -> LeagueSeasonRecord:
    """Convert a domain LeagueSeason to an ORM record."""

    return LeagueSeasonRecord(
        league_id=league_season.league_id,
        season=league_season.season,
        start_date=league_season.start_date,
        end_date=league_season.end_date,
        current=league_season.current,
        coverage=deepcopy(league_season.coverage),
    )


def to_domain(
    record: LeagueSeasonRecord,
) -> LeagueSeason:
    """Convert an ORM record to a domain LeagueSeason."""

    return LeagueSeason(
        league_id=record.league_id,
        season=record.season,
        start_date=record.start_date,
        end_date=record.end_date,
        current=record.current,
        coverage=deepcopy(record.coverage),
    )