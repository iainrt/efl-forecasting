from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Self
from src.models.team_match_stats import TeamMatchStats
from src.utils.parsers import parse_float


@dataclass
class Match:
    """Represents a football fixture and its result."""

    match_id: int
    league_id: int
    season: int
    round_name: str
    kickoff: datetime
    status: str

    home_team_id: int
    away_team_id: int

    referee: str | None = None
    venue_id: int | None = None
    venue_name: str | None = None

    home_goals: int | None = None
    away_goals: int | None = None

    home_ht_goals: int | None = None
    away_ht_goals: int | None = None

    home_ft_goals: int | None = None
    away_ft_goals: int | None = None

    home_et_goals: int | None = None
    away_et_goals: int | None = None

    home_penalties: int | None = None
    away_penalties: int | None = None

    home_stats: TeamMatchStats | None = None
    away_stats: TeamMatchStats | None = None

    @classmethod
    def from_json(cls, data: dict) -> Self:
        """Create a Match instance from an API-Football record."""

        fixture = data["fixture"]
        league = data["league"]
        teams = data["teams"]
        goals = data["goals"]
        score = data["score"]

        venue = fixture.get("venue") or {}
        halftime = score.get("halftime") or {}
        fulltime = score.get("fulltime") or {}
        extratime = score.get("extratime") or {}
        penalty = score.get("penalty") or {}

        statistics = data.get("statistics")

        return cls(
            match_id=fixture["id"],
            league_id=league["id"],
            season=league["season"],
            round_name=league["round"],
            kickoff=datetime.fromisoformat(fixture["date"]),
            status=fixture["status"]["short"],
            home_team_id=teams["home"]["id"],
            away_team_id=teams["away"]["id"],
            referee=fixture.get("referee"),
            venue_id=venue.get("id"),
            venue_name=venue.get("name"),
            home_goals=goals.get("home"),
            away_goals=goals.get("away"),
            home_ht_goals=halftime.get("home"),
            away_ht_goals=halftime.get("away"),
            home_ft_goals=fulltime.get("home"),
            away_ft_goals=fulltime.get("away"),
            home_et_goals=extratime.get("home"),
            away_et_goals=extratime.get("away"),
            home_penalties=penalty.get("home"),
            away_penalties=penalty.get("away"),
            home_stats=cls.extract_team_stats(
                fixture["id"],
                statistics,
                teams["home"]["id"],
            ),
            away_stats=cls.extract_team_stats(
                fixture["id"],
                statistics,
                teams["away"]["id"],
            ),
        )

    @property
    def is_regular_season(self) -> bool:
        """Determine whether this is a regular season fixture."""

        return self.round_name.startswith("Regular Season - ")

    @property
    def round_number(self) -> int | None:
        """Return the scheduled regular season round number."""

        if not self.is_regular_season:
            return None

        try:
            return int(self.round_name.rsplit(" - ", 1)[-1])
        except ValueError:
            return None

    @property
    def is_finished(self) -> bool:
        """Determine whether the match has finished."""

        return self.status in {"FT", "AET", "PEN"}

    @property
    def has_result(self) -> bool:
        """Determine whether a completed score is available."""

        return (
            self.is_finished
            and self.home_goals is not None
            and self.away_goals is not None
        )

    @property
    def total_goals(self) -> int | None:
        """Return the total number of goals scored."""

        if not self.has_result:
            return None

        return self.home_goals + self.away_goals

    @property
    def goal_difference(self) -> int | None:
        """Return the goal difference from the home team's perspective."""

        if not self.has_result:
            return None

        return self.home_goals - self.away_goals

    @property
    def result(self) -> str | None:
        """Return the score-based result: H, D or A."""

        if not self.has_result:
            return None

        if self.home_goals > self.away_goals:
            return "H"

        if self.home_goals < self.away_goals:
            return "A"

        return "D"

    @property
    def home_points(self) -> int | None:
        """Return league points earned by the home team."""

        if not self.is_regular_season or not self.has_result:
            return None

        return {"H": 3, "D": 1, "A": 0}[self.result]

    @property
    def away_points(self) -> int | None:
        """Return league points earned by the away team."""

        if not self.is_regular_season or not self.has_result:
            return None

        return {"H": 0, "D": 1, "A": 3}[self.result]

    @property
    def both_teams_scored(self) -> bool | None:
        """Determine whether both teams scored."""

        if not self.has_result:
            return None

        return self.home_goals > 0 and self.away_goals > 0

    @property
    def home_xg(self) -> float | None:
        """Expected goals for the home team."""

        if self.home_stats is None:
            return None

        return self.home_stats.xg


    @property
    def away_xg(self) -> float | None:
        """Expected goals for the away team."""

        if self.away_stats is None:
            return None

        return self.away_stats.xg

    @staticmethod
    def extract_xg(
        statistics: list[dict] | None,
        team_id: int,
    ) -> float | None:
        """Extract expected goals for a particular team."""

        for team_stats in statistics or []:

            if team_stats["team"]["id"] != team_id:
                continue

            for statistic in team_stats.get("statistics") or []:

                stat_type = (
                    statistic.get("type") or ""
                ).lower().replace("_", " ").strip()

                if stat_type in {"expected goals", "xg"}:

                    return parse_float(
                        statistic.get("value"),
                        minimum=0,
                    )

        return None

    @staticmethod
    def extract_team_stats(
        match_id: int,
        statistics: list[dict] | None,
        team_id: int,
    ) -> TeamMatchStats | None:
        """Find and transform statistics for a team."""

        for team_stats in statistics or []:

            if team_stats["team"]["id"] == team_id:

                if not team_stats.get("statistics"):
                    return None

                return TeamMatchStats.from_json(
                    match_id=match_id,
                    data=team_stats,
                )

        return None

    @property
    def xg_difference(self) -> float | None:
        """Home expected goals minus away expected goals."""

        if self.home_xg is None or self.away_xg is None:
            return None

        return self.home_xg - self.away_xg


    @property
    def total_xg(self) -> float | None:
        """Combined expected goals for both teams."""

        if self.home_xg is None or self.away_xg is None:
            return None

        return self.home_xg + self.away_xg


    @property
    def home_goals_minus_xg(self) -> float | None:
        """Home goals scored above or below expected goals."""

        if not self.has_result or self.home_xg is None:
            return None

        return self.home_goals - self.home_xg


    @property
    def away_goals_minus_xg(self) -> float | None:
        """Away goals scored above or below expected goals."""

        if not self.has_result or self.away_xg is None:
            return None

        return self.away_goals - self.away_xg

    def to_dict(self) -> dict:
        """Convert the Match instance into a dictionary."""

        return asdict(self)

    def __str__(self) -> str:
        """Return a readable fixture description."""

        return (
            f"Match {self.match_id}: "
            f"{self.home_team_id} v {self.away_team_id} "
            f"({self.kickoff:%Y-%m-%d})"
        )