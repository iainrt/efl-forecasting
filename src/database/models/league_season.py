from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class LeagueSeasonRecord(Base):
    """A specific season of a football competition."""

    __tablename__ = "league_seasons"

    __table_args__ = (
        CheckConstraint(
            "end_date >= start_date",
            name="ck_league_seasons_valid_dates",
        ),
    )

    league_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("leagues.league_id"),
        primary_key=True,
    )

    season: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("seasons.year"),
        primary_key=True,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    current: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    coverage: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    def __repr__(self) -> str:
        return (
            f"LeagueSeasonRecord("
            f"league_id={self.league_id}, "
            f"season={self.season})"
        )