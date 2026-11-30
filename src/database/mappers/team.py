from src.database.models.team import TeamRecord
from src.models.team import Team


def to_record(team: Team) -> TeamRecord:
    """Convert a domain Team to an ORM TeamRecord."""

    return TeamRecord(
        team_id=team.team_id,
        name=team.name,
        country=team.country,
        national=team.national,
        code=team.code,
        founded=team.founded,
        logo=team.logo,
    )


def to_domain(record: TeamRecord) -> Team:
    """Convert an ORM TeamRecord to a domain Team."""

    return Team(
        team_id=record.team_id,
        name=record.name,
        country=record.country,
        national=record.national,
        code=record.code,
        founded=record.founded,
        logo=record.logo,
    )