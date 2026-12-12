from collections.abc import Iterable

from sqlalchemy.orm import Session

from src.database.mappers import league as mapper
from src.database.models.league import LeagueRecord
from src.models.league import League
from src.repositories.base import BaseRepository


class LeagueRepository(BaseRepository[LeagueRecord]):

    def __init__(self, session: Session) -> None:

        super().__init__(session, LeagueRecord)

    def save(self, league: League) -> None:

        self.upsert(
            league.to_dict(),
            conflict_columns=("league_id",),
        )

    def save_many(
        self,
        leagues: Iterable[League],
    ) -> None:

        self.upsert_many(
            (league.to_dict() for league in leagues),
            conflict_columns=("league_id",),
        )

    def get_league(
        self,
        league_id: int,
    ) -> League | None:

        record = self.get(league_id)

        if record is None:
            return None

        return mapper.to_domain(record)

    def get_leagues(self) -> list[League]:

        return [
            mapper.to_domain(record)
            for record in self.get_all()
        ]