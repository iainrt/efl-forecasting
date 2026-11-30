from dataclasses import asdict, dataclass
from typing import Self


@dataclass
class League:
    """Represents a football competition."""

    league_id: int
    name: str
    competition_type: str
    country: str

    country_code: str | None = None
    logo: str | None = None
    flag: str | None = None

    @classmethod
    def from_json(cls, data: dict) -> Self:
        """Create a League instance from API-Football data."""

        league = data["league"]
        country = data["country"]

        return cls(
            league_id=league["id"],
            name=league["name"],
            competition_type=league["type"],
            country=country["name"],
            country_code=country.get("code"),
            logo=league.get("logo"),
            flag=country.get("flag"),
        )

    def to_dict(self) -> dict:
        """Convert the League instance into a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        """Return the league name."""

        return self.name