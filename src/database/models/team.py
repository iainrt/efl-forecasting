from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class TeamRecord(Base):
    """Database representation of a football team."""

    __tablename__ = "teams"

    __table_args__ = (
        CheckConstraint(
            "founded > 0",
            name="ck_teams_founded_positive",
        ),
    )

    team_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=False,
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    country: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    national: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    code: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    founded: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    logo: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"TeamRecord("
            f"team_id={self.team_id}, "
            f"name={self.name!r})"
        )