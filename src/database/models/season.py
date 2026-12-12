from sqlalchemy import CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class SeasonRecord(Base):
    """Football season identified by its starting year."""

    __tablename__ = "seasons"

    __table_args__ = (
        CheckConstraint(
            "year > 0",
            name="ck_seasons_year_positive",
        ),
    )

    year: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=False,
    )

    def __repr__(self) -> str:
        return f"SeasonRecord(year={self.year})"