from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import TypeVar

from src.api.client import APIFootballClient
from src.api.fixture_details import get_cached_match_details
from src.database.session import SessionLocal
from src.ingestion.extract import (
    extract_league,
    extract_matches,
    extract_teams,
)
from src.ingestion.validation import (
    validate_detailed_match,
    validate_season_data,
)
from src.models.league import League
from src.models.league_season import LeagueSeason
from src.models.match import Match
from src.models.season import Season
from src.models.team import Team
from src.models.team_match_stats import TeamMatchStats
from src.models.team_season import TeamSeason
from src.repositories import (
    LeagueRepository,
    LeagueSeasonRepository,
    MatchRepository,
    SeasonRepository,
    TeamRepository,
    TeamMatchStatsRepository,
    TeamSeasonRepository,
)


T = TypeVar("T")


def batched(
    items: Iterable[T],
    batch_size: int,
) -> Iterator[list[T]]:
    """Yield items in batches."""

    if batch_size < 1:
        raise ValueError("Batch size must be positive")

    batch = []

    for item in items:

        batch.append(item)

        if len(batch) == batch_size:

            yield batch

            batch = []

    if batch:
        yield batch


@dataclass
class SeasonIngestionResult:

    league_id: int
    season: int

    teams: int = 0
    fixtures: int = 0
    regular_season_fixtures: int = 0
    other_fixtures: int = 0

    completed_fixtures: int = 0
    detailed_fixtures_processed: int = 0
    detail_batches_processed: int = 0

    statistics_records_processed: int = 0
    fixtures_with_both_team_stats: int = 0
    fixtures_with_both_team_xg: int = 0


class SeasonIngestionService:
    """Coordinate extraction, transformation and persistence."""

    def __init__(
        self,
        client: APIFootballClient,
        *,
        session_factory=SessionLocal,
    ) -> None:

        self.client = client

        self.session_factory = session_factory

    def ingest(
        self,
        league_id: int,
        season: int,
        *,
        include_statistics: bool = True,
        refresh: bool = False,
    ) -> SeasonIngestionResult:

        result = SeasonIngestionResult(
            league_id=league_id,
            season=season,
        )

        print(
            f"\nStarting ingestion: "
            f"league={league_id}, season={season}"
        )

        # Stage 1: Extract data.

        league_data = extract_league(
            self.client,
            league_id,
            refresh=refresh,
        )

        team_data = extract_teams(
            self.client,
            league_id,
            season,
            refresh=refresh,
        )

        match_data = extract_matches(
            self.client,
            league_id,
            season,
            refresh=refresh,
        )

        # Stage 2: Transform data.

        league_record = next(
            (
                record
                for record in league_data["response"]
                if record["league"]["id"] == league_id
            ),
            None,
        )

        if league_record is None:
            raise ValueError("Requested league not found")

        season_record = next(
            (
                record
                for record in league_record["seasons"]
                if record["year"] == season
            ),
            None,
        )

        if season_record is None:
            raise ValueError("Requested season not found")

        league = League.from_json(league_record)

        season_model = Season(year=season)

        league_season = LeagueSeason.from_json(
            league_id,
            season_record,
        )

        teams = [
            Team.from_json(record)
            for record in team_data["response"]
        ]

        matches = [
            Match.from_json(record)
            for record in match_data["response"]
        ]

        memberships = [
            TeamSeason(
                team_id=team.team_id,
                league_id=league_id,
                season=season,
            )
            for team in teams
        ]

        # Stage 3: Validate data.

        validate_season_data(
            league_id,
            season,
            teams,
            matches,
        )

        result.teams = len(teams)

        result.fixtures = len(matches)

        result.regular_season_fixtures = sum(
            match.is_regular_season
            for match in matches
        )

        result.other_fixtures = (
            result.fixtures
            - result.regular_season_fixtures
        )

        completed_matches = [
            match
            for match in matches
            if match.has_result
        ]

        result.completed_fixtures = len(
            completed_matches
        )

        print("\nValidated foundation data:")

        print(f"Teams: {result.teams}")
        print(f"Fixtures: {result.fixtures}")
        print(
            f"Completed fixtures: "
            f"{result.completed_fixtures}"
        )

        # Stage 4: Persist foundation data.

        with self.session_factory.begin() as session:

            LeagueRepository(session).save(league)

            SeasonRepository(session).save(
                season_model
            )

            LeagueSeasonRepository(session).save(
                league_season
            )

            TeamRepository(session).save_many(
                teams
            )

            TeamSeasonRepository(session).save_many(
                memberships
            )

            MatchRepository(session).save_many(
                matches,
                include_statistics=False,
            )

        print("\nFoundation data committed.")

        # Stage 5: Enrich completed fixtures.

        if include_statistics:

            self._ingest_statistics(
                completed_matches,
                result,
                refresh=refresh,
            )

        return result

    def _ingest_statistics(
        self,
        matches: list[Match],
        result: SeasonIngestionResult,
        *,
        refresh: bool,
    ) -> None:

        # Stable ordering makes batches reproducible
        # for an unchanged set of completed fixtures.

        matches = sorted(
            matches,
            key=lambda match: match.match_id,
        )

        total_batches = (len(matches) + 19) // 20

        for batch_number, batch in enumerate(
            batched(matches, 20),
            start=1,
        ):

            print(
                f"\nDetail batch "
                f"{batch_number}/{total_batches}"
            )

            original_matches = {
                match.match_id: match
                for match in batch
            }

            match_ids = list(original_matches)

            # No database transaction is open
            # during this API/cache operation.

            records = get_cached_match_details(
                self.client,
                result.league_id,
                result.season,
                match_ids,
                refresh=refresh,
            )

            detailed_matches = [
                Match.from_json(record)
                for record in records
            ]

            statistics: list[TeamMatchStats] = []

            for detailed in detailed_matches:

                original = original_matches[
                    detailed.match_id
                ]

                validate_detailed_match(
                    original,
                    detailed,
                )

                for stats in (
                    detailed.home_stats,
                    detailed.away_stats,
                ):

                    if stats is not None:

                        statistics.append(stats)

            # Enrich statistics only. Do not overwrite
            # basic fixture data with cached detail data.

            with self.session_factory.begin() as session:

                repository = TeamMatchStatsRepository(
                    session
                )

                repository.save_many(statistics)

            # Update counters only after a successful commit.

            result.detail_batches_processed += 1

            result.detailed_fixtures_processed += len(
                detailed_matches
            )

            result.statistics_records_processed += len(
                statistics
            )

            result.fixtures_with_both_team_stats += sum(
                match.home_stats is not None
                and match.away_stats is not None
                for match in detailed_matches
            )

            result.fixtures_with_both_team_xg += sum(
                match.home_xg is not None
                and match.away_xg is not None
                for match in detailed_matches
            )

            print(
                f"Committed {len(statistics)} "
                f"team statistics records"
            )

            print(
                f"Progress: "
                f"{result.detailed_fixtures_processed}"
                f"/{len(matches)} fixtures"
            )