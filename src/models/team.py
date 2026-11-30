from dataclasses import asdict, dataclass
from typing import Self


@dataclass
class Team:
    """Represents a football team."""

    team_id: int
    name: str
    country: str
    national: bool
    code: str | None = None
    founded: int | None = None
    logo: str | None = None

    @classmethod
    def from_json(cls, data: dict) -> Self:
        """Create a Team instance from an API-Football record."""

        team = data["team"]

        return cls(
            team_id=team["id"],
            name=team["name"],
            country=team["country"],
            national=team["national"],
            code=team.get("code"),
            founded=team.get("founded"),
            logo=team.get("logo"),
        )

    def to_dict(self) -> dict:
        """Convert the Team instance into a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        """Return the team name."""

        return self.name