from src.database.models.team_season import (
    TeamSeasonRecord,
)
from src.models.team_season import TeamSeason


def to_record(
    team_season: TeamSeason,
) -> TeamSeasonRecord:
    """Convert a domain TeamSeason to an ORM record."""

    return TeamSeasonRecord(
        team_id=team_season.team_id,
        league_id=team_season.league_id,
        season=team_season.season,
    )


def to_domain(
    record: TeamSeasonRecord,
) -> TeamSeason:
    """Convert an ORM record to a domain TeamSeason."""

    return TeamSeason(
        team_id=record.team_id,
        league_id=record.league_id,
        season=record.season,
    )