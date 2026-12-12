from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.mappers import team as mapper
from src.database.models.team import TeamRecord
from src.models.team import Team
from src.repositories.base import BaseRepository


class TeamRepository(BaseRepository[TeamRecord]):

    def __init__(self, session: Session) -> None:

        super().__init__(session, TeamRecord)

    def save(self, team: Team) -> None:

        self.upsert(
            team.to_dict(),
            conflict_columns=("team_id",),
        )

    def save_many(
        self,
        teams: Iterable[Team],
    ) -> None:

        self.upsert_many(
            (team.to_dict() for team in teams),
            conflict_columns=("team_id",),
        )

    def get_team(
        self,
        team_id: int,
    ) -> Team | None:

        record = self.get(team_id)

        if record is None:
            return None

        return mapper.to_domain(record)

    def get_teams(self) -> list[Team]:

        statement = (
            select(TeamRecord)
            .order_by(TeamRecord.name)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]

    def search_by_name(
        self,
        name: str,
    ) -> list[Team]:

        statement = (
            select(TeamRecord)
            .where(
                TeamRecord.name.icontains(
                    name,
                    autoescape=True,
                )
            )
            .order_by(TeamRecord.name)
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]