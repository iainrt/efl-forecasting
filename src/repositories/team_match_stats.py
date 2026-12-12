from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.mappers import team_match_stats as mapper
from src.database.models.team_match_stats import (
    TeamMatchStatsRecord,
)
from src.models.team_match_stats import TeamMatchStats
from src.repositories.base import BaseRepository


class TeamMatchStatsRepository(
    BaseRepository[TeamMatchStatsRecord]
):

    def __init__(self, session: Session) -> None:

        super().__init__(session, TeamMatchStatsRecord)

    def save(
        self,
        stats: TeamMatchStats,
    ) -> None:

        self.upsert(
            stats.to_dict(),
            conflict_columns=("match_id", "team_id"),
            preserve_nulls=True,
        )

    def save_many(
        self,
        statistics: Iterable[TeamMatchStats],
    ) -> None:

        self.upsert_many(
            (stats.to_dict() for stats in statistics),
            conflict_columns=("match_id", "team_id"),
            preserve_nulls=True,
        )

    def get_stats(
        self,
        match_id: int,
        team_id: int,
    ) -> TeamMatchStats | None:

        record = self.get({
            "match_id": match_id,
            "team_id": team_id,
        })

        if record is None:
            return None

        return mapper.to_domain(record)

    def get_by_match(
        self,
        match_id: int,
    ) -> list[TeamMatchStats]:

        statement = (
            select(TeamMatchStatsRecord)
            .where(
                TeamMatchStatsRecord.match_id == match_id
            )
        )

        records = self.session.scalars(
            statement
        ).all()

        return [
            mapper.to_domain(record)
            for record in records
        ]

    def get_records_by_match_ids(
        self,
        match_ids: Iterable[int],
    ) -> list[TeamMatchStatsRecord]:

        match_ids = list(dict.fromkeys(match_ids))

        if not match_ids:
            return []

        records = []

        for start in range(0, len(match_ids), 1000):

            batch = match_ids[start:start + 1000]

            statement = (
                select(TeamMatchStatsRecord)
                .where(
                    TeamMatchStatsRecord.match_id.in_(batch)
                )
            )

            records.extend(
                self.session.scalars(statement).all()
            )

        return records