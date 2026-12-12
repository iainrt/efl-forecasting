from sqlalchemy import (
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class TeamSeasonRecord(Base):
    """A team's membership of a league season."""

    __tablename__ = "team_seasons"

    __table_args__ = (
        ForeignKeyConstraint(
            ["league_id", "season"],
            [
                "league_seasons.league_id",
                "league_seasons.season",
            ],
            name="fk_team_seasons_league_season",
        ),
        Index(
            "ix_team_seasons_league_season",
            "league_id",
            "season",
        ),
    )

    team_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teams.team_id"),
        primary_key=True,
    )

    league_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    season: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    def __repr__(self) -> str:
        return (
            f"TeamSeasonRecord("
            f"team_id={self.team_id}, "
            f"league_id={self.league_id}, "
            f"season={self.season})"
        )