from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.mappers import league_season as mapper
from src.database.models.league_season import (
    LeagueSeasonRecord,
)
from src.models.league_season import LeagueSeason
from src.repositories.base import BaseRepository


class LeagueSeasonRepository(
    BaseRepository[LeagueSeasonRecord]
):

    def __init__(self, session: Session) -> None:

        super().__init__(session, LeagueSeasonRecord)

    def save(
        self,
        league_season: LeagueSeason,
    ) -> None:

        self.upsert(
            league_season.to_dict(),
            conflict_columns=("league_id", "season"),
        )

    def save_many(
        self,
        league_seasons: Iterable[LeagueSeason],
    ) -> None:

        self.upsert_many(
            (
                league_season.to_dict()
                for league_season in league_seasons
            ),
            conflict_columns=("league_id", "season"),
        )

    def get_league_season(
        self,
        league_id: int,
        season: int,
    ) -> LeagueSeason | None:

        record = self.get({
            "league_id": league_id,
            "season": season,
        })

        if record is None:
            return None

        return mapper.to_domain(record)

    def get_by_league(
        self,
        league_id: int,
    ) -> list[LeagueSeason]:

        statement = (
            select(LeagueSeasonRecord)
            .where(
                LeagueSeasonRecord.league_id == league_id
            )
            .order_by(LeagueSeasonRecord.season)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]

    def get_current(self) -> list[LeagueSeason]:

        statement = (
            select(LeagueSeasonRecord)
            .where(
                LeagueSeasonRecord.current.is_(True)
            )
            .order_by(LeagueSeasonRecord.league_id)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]