from dataclasses import asdict, dataclass
from typing import Self

from src.utils.parsers import (
    parse_float,
    parse_int,
    parse_percentage,
)


@dataclass
class TeamMatchStats:
    """Represents one team's statistics in a match."""

    match_id: int
    team_id: int

    # Shooting statistics
    shots_on_target: int | None = None
    shots_off_target: int | None = None
    total_shots: int | None = None
    blocked_shots: int | None = None
    shots_inside_box: int | None = None
    shots_outside_box: int | None = None

    # General play
    fouls: int | None = None
    corners: int | None = None
    offsides: int | None = None
    possession: float | None = None

    # Discipline
    yellow_cards: int | None = None
    red_cards: int | None = None

    # Goalkeeping
    goalkeeper_saves: int | None = None

    # Passing
    total_passes: int | None = None
    accurate_passes: int | None = None
    pass_accuracy: float | None = None

    # Advanced statistics
    xg: float | None = None
    goals_prevented: float | None = None

    @classmethod
    def from_json(
        cls,
        match_id: int,
        data: dict,
    ) -> Self:
        """Create team match statistics from API data."""

        statistics = {
            item["type"]: item.get("value")
            for item in data.get("statistics") or []
        }

        return cls(
            match_id=match_id,
            team_id=data["team"]["id"],

            shots_on_target=parse_int(
                statistics.get("Shots on Goal"),
                minimum=0,
            ),
            shots_off_target=parse_int(
                statistics.get("Shots off Goal"),
                minimum=0,
            ),
            total_shots=parse_int(
                statistics.get("Total Shots"),
                minimum=0,
            ),
            blocked_shots=parse_int(
                statistics.get("Blocked Shots"),
                minimum=0,
            ),
            shots_inside_box=parse_int(
                statistics.get("Shots insidebox"),
                minimum=0,
            ),
            shots_outside_box=parse_int(
                statistics.get("Shots outsidebox"),
                minimum=0,
            ),
            fouls=parse_int(
                statistics.get("Fouls"),
                minimum=0,
            ),
            corners=parse_int(
                statistics.get("Corner Kicks"),
                minimum=0,
            ),
            offsides=parse_int(
                statistics.get("Offsides"),
                minimum=0,
            ),
            possession=parse_percentage(
                statistics.get("Ball Possession"),
            ),
            yellow_cards=parse_int(
                statistics.get("Yellow Cards"),
                minimum=0,
            ),
            red_cards=parse_int(
                statistics.get("Red Cards"),
                minimum=0,
            ),
            goalkeeper_saves=parse_int(
                statistics.get("Goalkeeper Saves"),
                minimum=0,
            ),
            total_passes=parse_int(
                statistics.get("Total passes"),
                minimum=0,
            ),
            accurate_passes=parse_int(
                statistics.get("Passes accurate"),
                minimum=0,
            ),
            pass_accuracy=parse_percentage(
                statistics.get("Passes %"),
            ),
            xg=parse_float(
                statistics.get("expected_goals"),
                minimum=0,
            ),
            goals_prevented=parse_float(
                statistics.get("goals_prevented"),
            ),
        )

    def to_dict(self) -> dict:
        """Return the statistics as a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        return (
            f"Match {self.match_id} - "
            f"Team {self.team_id} statistics"
        )

    @property
    def shot_accuracy(self) -> float | None:
        """Percentage of total shots that were on target."""

        if (
            self.total_shots is None
            or self.total_shots == 0
            or self.shots_on_target is None
        ):
            return None

        return (
            self.shots_on_target / self.total_shots
        ) * 100

    @property
    def xg_per_shot(self) -> float | None:
        """Average expected goals per shot."""

        if (
            self.total_shots is None
            or self.total_shots == 0
            or self.xg is None
        ):
            return None

        return self.xg / self.total_shots

    @property
    def calculated_pass_accuracy(self) -> float | None:
        """Calculate pass accuracy from recorded pass counts."""

        if (
            self.total_passes is None
            or self.total_passes <= 0
            or self.accurate_passes is None
            or self.accurate_passes < 0
            or self.accurate_passes > self.total_passes
        ):
            return None

        return (
            self.accurate_passes / self.total_passes
        ) * 100