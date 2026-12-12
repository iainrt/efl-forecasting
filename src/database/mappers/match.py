from collections.abc import Iterable

from src.database.mappers import (
    team_match_stats as stats_mapper,
)
from src.database.models.match import MatchRecord
from src.database.models.team_match_stats import (
    TeamMatchStatsRecord,
)
from src.models.match import Match


def to_record(match: Match) -> MatchRecord:
    """Convert a domain Match to an ORM record."""

    return MatchRecord(
        match_id=match.match_id,
        league_id=match.league_id,
        season=match.season,
        round_name=match.round_name,
        kickoff=match.kickoff,
        status=match.status,
        home_team_id=match.home_team_id,
        away_team_id=match.away_team_id,
        referee=match.referee,
        venue_id=match.venue_id,
        venue_name=match.venue_name,
        home_goals=match.home_goals,
        away_goals=match.away_goals,
        home_ht_goals=match.home_ht_goals,
        away_ht_goals=match.away_ht_goals,
        home_ft_goals=match.home_ft_goals,
        away_ft_goals=match.away_ft_goals,
        home_et_goals=match.home_et_goals,
        away_et_goals=match.away_et_goals,
        home_penalties=match.home_penalties,
        away_penalties=match.away_penalties,
    )


def to_stats_records(
    match: Match,
) -> list[TeamMatchStatsRecord]:
    """Extract and validate the match's statistics records."""

    records = []

    for expected_team_id, stats in (
        (match.home_team_id, match.home_stats),
        (match.away_team_id, match.away_stats),
    ):

        if stats is None:
            continue

        if stats.match_id != match.match_id:
            raise ValueError(
                "Statistics belong to a different match"
            )

        if stats.team_id != expected_team_id:
            raise ValueError(
                "Statistics belong to an incorrect team"
            )

        records.append(
            stats_mapper.to_record(stats)
        )

    return records


def to_domain(
    record: MatchRecord,
    stats_records: Iterable[TeamMatchStatsRecord] = (),
) -> Match:
    """Reconstruct a Match and its available statistics."""

    stats_by_team = {}

    valid_team_ids = {
        record.home_team_id,
        record.away_team_id,
    }

    for stats_record in stats_records:

        if stats_record.match_id != record.match_id:
            raise ValueError(
                "Statistics belong to a different match"
            )

        if stats_record.team_id not in valid_team_ids:
            raise ValueError(
                "Statistics belong to a non-participating team"
            )

        if stats_record.team_id in stats_by_team:
            raise ValueError(
                "Duplicate team statistics"
            )

        stats_by_team[stats_record.team_id] = (
            stats_mapper.to_domain(stats_record)
        )

    return Match(
        match_id=record.match_id,
        league_id=record.league_id,
        season=record.season,
        round_name=record.round_name,
        kickoff=record.kickoff,
        status=record.status,
        home_team_id=record.home_team_id,
        away_team_id=record.away_team_id,
        referee=record.referee,
        venue_id=record.venue_id,
        venue_name=record.venue_name,
        home_goals=record.home_goals,
        away_goals=record.away_goals,
        home_ht_goals=record.home_ht_goals,
        away_ht_goals=record.away_ht_goals,
        home_ft_goals=record.home_ft_goals,
        away_ft_goals=record.away_ft_goals,
        home_et_goals=record.home_et_goals,
        away_et_goals=record.away_et_goals,
        home_penalties=record.home_penalties,
        away_penalties=record.away_penalties,
        home_stats=stats_by_team.get(
            record.home_team_id
        ),
        away_stats=stats_by_team.get(
            record.away_team_id
        ),
    )