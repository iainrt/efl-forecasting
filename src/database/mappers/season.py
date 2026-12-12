from src.database.models.season import SeasonRecord
from src.models.season import Season


def to_record(season: Season) -> SeasonRecord:
    """Convert a domain Season to an ORM record."""

    return SeasonRecord(
        year=season.year,
    )


def to_domain(record: SeasonRecord) -> Season:
    """Convert an ORM record to a domain Season."""

    return Season(
        year=record.year,
    )