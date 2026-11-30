from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Self


@dataclass
class LeagueSeason:
    """Represents a football league in a particular season."""

    league_id: int
    season: int
    start_date: date
    end_date: date
    current: bool

    coverage: dict = field(default_factory=dict)

    @classmethod
    def from_json(
        cls,
        league_id: int,
        data: dict,
    ) -> Self:
        """Create a LeagueSeason from API-Football data."""

        return cls(
            league_id=league_id,
            season=data["year"],
            start_date=date.fromisoformat(data["start"]),
            end_date=date.fromisoformat(data["end"]),
            current=data["current"],
            coverage=data.get("coverage") or {},
        )

    @property
    def duration_days(self) -> int:
        """Return the number of days between season dates."""

        return (self.end_date - self.start_date).days

    def to_dict(self) -> dict:
        """Convert the LeagueSeason into a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        """Return a readable league-season identifier."""

        return f"League {self.league_id} - {self.season}"