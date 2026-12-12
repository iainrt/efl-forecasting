from src.database.models.team_match_stats import (
    TeamMatchStatsRecord,
)
from src.models.team_match_stats import TeamMatchStats


def to_record(
    stats: TeamMatchStats,
) -> TeamMatchStatsRecord:
    """Convert domain team statistics to an ORM record."""

    return TeamMatchStatsRecord(
        match_id=stats.match_id,
        team_id=stats.team_id,
        shots_on_target=stats.shots_on_target,
        shots_off_target=stats.shots_off_target,
        total_shots=stats.total_shots,
        blocked_shots=stats.blocked_shots,
        shots_inside_box=stats.shots_inside_box,
        shots_outside_box=stats.shots_outside_box,
        fouls=stats.fouls,
        corners=stats.corners,
        offsides=stats.offsides,
        possession=stats.possession,
        yellow_cards=stats.yellow_cards,
        red_cards=stats.red_cards,
        goalkeeper_saves=stats.goalkeeper_saves,
        total_passes=stats.total_passes,
        accurate_passes=stats.accurate_passes,
        pass_accuracy=stats.pass_accuracy,
        xg=stats.xg,
        goals_prevented=stats.goals_prevented,
    )


def to_domain(
    record: TeamMatchStatsRecord,
) -> TeamMatchStats:
    """Convert an ORM record to domain team statistics."""

    return TeamMatchStats(
        match_id=record.match_id,
        team_id=record.team_id,
        shots_on_target=record.shots_on_target,
        shots_off_target=record.shots_off_target,
        total_shots=record.total_shots,
        blocked_shots=record.blocked_shots,
        shots_inside_box=record.shots_inside_box,
        shots_outside_box=record.shots_outside_box,
        fouls=record.fouls,
        corners=record.corners,
        offsides=record.offsides,
        possession=record.possession,
        yellow_cards=record.yellow_cards,
        red_cards=record.red_cards,
        goalkeeper_saves=record.goalkeeper_saves,
        total_passes=record.total_passes,
        accurate_passes=record.accurate_passes,
        pass_accuracy=record.pass_accuracy,
        xg=record.xg,
        goals_prevented=record.goals_prevented,
    )