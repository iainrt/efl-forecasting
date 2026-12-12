from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.mappers import season as mapper
from src.database.models.season import SeasonRecord
from src.models.season import Season
from src.repositories.base import BaseRepository


class SeasonRepository(BaseRepository[SeasonRecord]):

    def __init__(self, session: Session) -> None:

        super().__init__(session, SeasonRecord)

    def save(self, season: Season) -> None:

        self.upsert(
            season.to_dict(),
            conflict_columns=("year",),
        )

    def save_many(
        self,
        seasons: Iterable[Season],
    ) -> None:

        self.upsert_many(
            (season.to_dict() for season in seasons),
            conflict_columns=("year",),
        )

    def get_season(
        self,
        year: int,
    ) -> Season | None:

        record = self.get(year)

        if record is None:
            return None

        return mapper.to_domain(record)

    def get_seasons(self) -> list[Season]:

        statement = (
            select(SeasonRecord)
            .order_by(SeasonRecord.year)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]