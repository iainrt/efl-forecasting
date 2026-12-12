from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.mappers import team as team_mapper
from src.database.mappers import team_season as mapper
from src.database.models.team import TeamRecord
from src.database.models.team_season import (
    TeamSeasonRecord,
)
from src.models.team import Team
from src.models.team_season import TeamSeason
from src.repositories.base import BaseRepository


class TeamSeasonRepository(
    BaseRepository[TeamSeasonRecord]
):

    def __init__(self, session: Session) -> None:

        super().__init__(session, TeamSeasonRecord)

    def save(
        self,
        team_season: TeamSeason,
    ) -> None:

        self.upsert(
            team_season.to_dict(),
            conflict_columns=(
                "team_id",
                "league_id",
                "season",
            ),
        )

    def save_many(
        self,
        team_seasons: Iterable[TeamSeason],
    ) -> None:

        self.upsert_many(
            (
                team_season.to_dict()
                for team_season in team_seasons
            ),
            conflict_columns=(
                "team_id",
                "league_id",
                "season",
            ),
        )

    def get_memberships(
        self,
        league_id: int,
        season: int,
    ) -> list[TeamSeason]:

        statement = (
            select(TeamSeasonRecord)
            .where(
                TeamSeasonRecord.league_id == league_id,
                TeamSeasonRecord.season == season,
            )
            .order_by(TeamSeasonRecord.team_id)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]

    def get_teams(
        self,
        league_id: int,
        season: int,
    ) -> list[Team]:

        statement = (
            select(TeamRecord)
            .join(
                TeamSeasonRecord,
                TeamRecord.team_id
                == TeamSeasonRecord.team_id,
            )
            .where(
                TeamSeasonRecord.league_id == league_id,
                TeamSeasonRecord.season == season,
            )
            .order_by(TeamRecord.name)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            team_mapper.to_domain(record)
            for record in records
        ]