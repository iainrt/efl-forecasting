from sqlalchemy import (
    CheckConstraint,
    Float,
    ForeignKey,
    Index,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


COUNT_COLUMNS = (
    "shots_on_target",
    "shots_off_target",
    "total_shots",
    "blocked_shots",
    "shots_inside_box",
    "shots_outside_box",
    "fouls",
    "corners",
    "offsides",
    "yellow_cards",
    "red_cards",
    "goalkeeper_saves",
    "total_passes",
    "accurate_passes",
)


class TeamMatchStatsRecord(Base):
    """A team's statistical performance in a fixture."""

    __tablename__ = "team_match_stats"

    __table_args__ = (
        *(
            CheckConstraint(
                f"{column} >= 0",
                name=(
                    f"ck_team_match_stats_"
                    f"{column}_nonnegative"
                ),
            )
            for column in COUNT_COLUMNS
        ),
        CheckConstraint(
            "possession BETWEEN 0 AND 100",
            name="ck_team_match_stats_possession",
        ),
        CheckConstraint(
            "pass_accuracy BETWEEN 0 AND 100",
            name="ck_team_match_stats_pass_accuracy",
        ),
        CheckConstraint(
            "xg >= 0",
            name="ck_team_match_stats_xg_nonnegative",
        ),
        CheckConstraint(
            "accurate_passes <= total_passes",
            name="ck_team_match_stats_accurate_passes",
        ),
        Index(
            "ix_team_match_stats_team_id",
            "team_id",
        ),
    )

    match_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("matches.match_id"),
        primary_key=True,
    )

    team_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teams.team_id"),
        primary_key=True,
    )

    shots_on_target: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    shots_off_target: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    total_shots: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    blocked_shots: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    shots_inside_box: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    shots_outside_box: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    fouls: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    corners: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    offsides: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    possession: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    yellow_cards: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    red_cards: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    goalkeeper_saves: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    total_passes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    accurate_passes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    pass_accuracy: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    xg: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    goals_prevented: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"TeamMatchStatsRecord("
            f"match_id={self.match_id}, "
            f"team_id={self.team_id})"
        )