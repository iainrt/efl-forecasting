from sqlalchemy import Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class LeagueRecord(Base):
    """Permanent football competition information."""

    __tablename__ = "leagues"

    league_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=False,
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    competition_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    country: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    country_code: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    logo: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    flag: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"LeagueRecord("
            f"league_id={self.league_id}, "
            f"name={self.name!r})"
        )