from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


SCORE_COLUMNS = (
    "home_goals",
    "away_goals",
    "home_ht_goals",
    "away_ht_goals",
    "home_ft_goals",
    "away_ft_goals",
    "home_et_goals",
    "away_et_goals",
    "home_penalties",
    "away_penalties",
)


class MatchRecord(Base):
    """Database representation of a football fixture."""

    __tablename__ = "matches"

    __table_args__ = (
        ForeignKeyConstraint(
            ["league_id", "season"],
            [
                "league_seasons.league_id",
                "league_seasons.season",
            ],
            name="fk_matches_league_season",
        ),
        CheckConstraint(
            "home_team_id <> away_team_id",
            name="ck_matches_different_teams",
        ),
        *(
            CheckConstraint(
                f"{column} >= 0",
                name=f"ck_matches_{column}_nonnegative",
            )
            for column in SCORE_COLUMNS
        ),
        Index(
            "ix_matches_league_season_kickoff",
            "league_id",
            "season",
            "kickoff",
        ),
        Index(
            "ix_matches_home_team_kickoff",
            "home_team_id",
            "kickoff",
        ),
        Index(
            "ix_matches_away_team_kickoff",
            "away_team_id",
            "kickoff",
        ),
    )

    match_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=False,
    )

    league_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    season: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    round_name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    kickoff: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    home_team_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teams.team_id"),
        nullable=False,
    )

    away_team_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teams.team_id"),
        nullable=False,
    )

    referee: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    venue_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    venue_name: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    home_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    away_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    home_ht_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    away_ht_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    home_ft_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    away_ft_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    home_et_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    away_et_goals: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    home_penalties: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    away_penalties: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"MatchRecord("
            f"match_id={self.match_id}, "
            f"home_team_id={self.home_team_id}, "
            f"away_team_id={self.away_team_id})"
        )