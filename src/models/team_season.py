from dataclasses import asdict, dataclass
from typing import Self


@dataclass
class TeamSeason:
    """Represents a team's participation in a league season."""

    team_id: int
    league_id: int
    season: int

    @classmethod
    def from_json(
        cls,
        league_id: int,
        season: int,
        data: dict,
    ) -> Self:
        """Create a TeamSeason from API-Football team data."""

        return cls(
            team_id=data["team"]["id"],
            league_id=league_id,
            season=season,
        )

    def to_dict(self) -> dict:
        """Convert the TeamSeason into a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        """Return a readable team-season identifier."""

        return (
            f"Team {self.team_id} - "
            f"League {self.league_id} - "
            f"Season {self.season}"
        )