from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from src.database.mappers import match as mapper
from src.database.mappers import team_match_stats as stats_mapper
from src.database.models.match import MatchRecord
from src.database.models.team_match_stats import (
    TeamMatchStatsRecord,
)
from src.models.match import Match
from src.repositories.base import BaseRepository
from src.repositories.team_match_stats import (
    TeamMatchStatsRepository,
)


class MatchRepository(BaseRepository[MatchRecord]):

    FINISHED_STATUSES = ("FT", "AET", "PEN")

    def __init__(self, session: Session) -> None:

        super().__init__(session, MatchRecord)

        self.stats_repository = (
            TeamMatchStatsRepository(session)
        )

    @staticmethod
    def _record_values(
        record: MatchRecord,
    ) -> dict[str, Any]:

        return {
            column.name: getattr(record, column.name)
            for column in MatchRecord.__table__.columns
        }

    def save(
        self,
        match: Match,
        *,
        include_statistics: bool = True,
    ) -> None:

        self.save_many(
            [match],
            include_statistics=include_statistics,
        )

    def save_many(
        self,
        matches: Iterable[Match],
        *,
        include_statistics: bool = True,
    ) -> None:

        matches = list(matches)

        if not matches:
            return

        match_rows = []
        statistics = []

        for match in matches:

            record = mapper.to_record(match)

            match_rows.append(
                self._record_values(record)
            )

            if include_statistics:

                stats_records = (
                    mapper.to_stats_records(match)
                )

                statistics.extend(
                    stats_mapper.to_domain(record)
                    for record in stats_records
                )

        self.upsert_many(
            match_rows,
            conflict_columns=("match_id",),
        )

        if include_statistics:

            self.stats_repository.save_many(
                statistics
            )

    def get_match(
        self,
        match_id: int,
        *,
        include_statistics: bool = True,
    ) -> Match | None:

        record = self.get(match_id)

        if record is None:
            return None

        if not include_statistics:

            return mapper.to_domain(record)

        statistics = (
            self.stats_repository.get_records_by_match_ids(
                [match_id]
            )
        )

        return mapper.to_domain(
            record,
            statistics,
        )

    def _to_domain_matches(
        self,
        records: Iterable[MatchRecord],
        *,
        include_statistics: bool,
    ) -> list[Match]:

        records = list(records)

        if not include_statistics:

            return [
                mapper.to_domain(record)
                for record in records
            ]

        match_ids = [
            record.match_id
            for record in records
        ]

        statistics = (
            self.stats_repository.get_records_by_match_ids(
                match_ids
            )
        )

        stats_by_match: dict[
            int,
            list[TeamMatchStatsRecord],
        ] = defaultdict(list)

        for stats in statistics:

            stats_by_match[stats.match_id].append(
                stats
            )

        return [
            mapper.to_domain(
                record,
                stats_by_match[record.match_id],
            )
            for record in records
        ]

    def get_by_league_season(
        self,
        league_id: int,
        season: int,
        *,
        regular_season_only: bool = False,
        finished_only: bool = False,
        include_statistics: bool = False,
    ) -> list[Match]:

        statement = (
            select(MatchRecord)
            .where(
                MatchRecord.league_id == league_id,
                MatchRecord.season == season,
            )
        )

        if regular_season_only:

            statement = statement.where(
                MatchRecord.round_name.startswith(
                    "Regular Season - "
                )
            )

        if finished_only:

            statement = statement.where(
                MatchRecord.status.in_(
                    self.FINISHED_STATUSES
                ),
                MatchRecord.home_goals.is_not(None),
                MatchRecord.away_goals.is_not(None),
            )

        statement = statement.order_by(
            MatchRecord.kickoff,
            MatchRecord.match_id,
        )

        records = self.session.scalars(
            statement
        ).all()

        return self._to_domain_matches(
            records,
            include_statistics=include_statistics,
        )

    def get_by_team(
        self,
        team_id: int,
        *,
        league_id: int | None = None,
        season: int | None = None,
        before: datetime | None = None,
        finished_only: bool = False,
        include_statistics: bool = False,
    ) -> list[Match]:

        statement = (
            select(MatchRecord)
            .where(
                or_(
                    MatchRecord.home_team_id == team_id,
                    MatchRecord.away_team_id == team_id,
                )
            )
        )

        if league_id is not None:

            statement = statement.where(
                MatchRecord.league_id == league_id
            )

        if season is not None:

            statement = statement.where(
                MatchRecord.season == season
            )

        if before is not None:

            if (
                before.tzinfo is None
                or before.utcoffset() is None
            ):
                raise ValueError(
                    "Cutoff must be timezone-aware"
                )

            statement = statement.where(
                MatchRecord.kickoff < before
            )

        if finished_only:

            statement = statement.where(
                MatchRecord.status.in_(
                    self.FINISHED_STATUSES
                ),
                MatchRecord.home_goals.is_not(None),
                MatchRecord.away_goals.is_not(None),
            )

        statement = statement.order_by(
            MatchRecord.kickoff,
            MatchRecord.match_id,
        )

        records = self.session.scalars(
            statement
        ).all()

        return self._to_domain_matches(
            records,
            include_statistics=include_statistics,
        )