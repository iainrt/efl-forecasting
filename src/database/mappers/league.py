from src.database.models.league import LeagueRecord
from src.models.league import League


def to_record(league: League) -> LeagueRecord:
    """Convert a domain League to an ORM record."""

    return LeagueRecord(
        league_id=league.league_id,
        name=league.name,
        competition_type=league.competition_type,
        country=league.country,
        country_code=league.country_code,
        logo=league.logo,
        flag=league.flag,
    )


def to_domain(record: LeagueRecord) -> League:
    """Convert an ORM record to a domain League."""

    return League(
        league_id=record.league_id,
        name=record.name,
        competition_type=record.competition_type,
        country=record.country,
        country_code=record.country_code,
        logo=record.logo,
        flag=record.flag,
    )