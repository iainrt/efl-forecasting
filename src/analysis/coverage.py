from dataclasses import dataclass, fields

from src.models.match import Match
from src.models.team_match_stats import TeamMatchStats


STATISTIC_FIELDS = tuple(
    field.name
    for field in fields(TeamMatchStats)
    if field.name not in {"match_id", "team_id"}
)


@dataclass
class StatisticCoverage:
    """Availability of one statistic within a dataset."""

    statistic: str
    available: int
    possible: int

    @property
    def percentage(self) -> float | None:

        if self.possible == 0:
            return None

        return (
            self.available / self.possible
        ) * 100


def select_sample(
    matches: list[Match],
    sample_size: int = 20,
) -> list[Match]:
    """Select completed regular-season fixtures across a season."""

    if sample_size < 1:
        raise ValueError(
            "Sample size must be at least 1"
        )

    eligible = sorted(
        (
            match
            for match in matches
            if match.is_regular_season
            and match.has_result
        ),
        key=lambda match: (
            match.kickoff,
            match.match_id,
        ),
    )

    if len(eligible) <= sample_size:
        return eligible

    if sample_size == 1:
        return [eligible[len(eligible) // 2]]

    indexes = [
        round(
            index * (len(eligible) - 1)
            / (sample_size - 1)
        )
        for index in range(sample_size)
    ]

    return [
        eligible[index]
        for index in indexes
    ]


def calculate_coverage(
    matches: list[Match],
) -> list[StatisticCoverage]:
    """Calculate availability for every team statistic."""

    team_stats = [
        stats
        for match in matches
        for stats in (
            match.home_stats,
            match.away_stats,
        )
    ]

    possible = len(team_stats)

    return [
        StatisticCoverage(
            statistic=statistic,
            available=sum(
                getattr(stats, statistic, None)
                is not None
                for stats in team_stats
            ),
            possible=possible,
        )
        for statistic in STATISTIC_FIELDS
    ]