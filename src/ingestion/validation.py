from src.models.match import Match
from src.models.team import Team


def validate_season_data(
    league_id: int,
    season: int,
    teams: list[Team],
    matches: list[Match],
) -> None:
    """Validate consistency of a league-season dataset."""

    if not teams:
        raise ValueError("No teams supplied")

    if not matches:
        raise ValueError("No matches supplied")

    team_ids = {
        team.team_id
        for team in teams
    }

    if len(team_ids) != len(teams):
        raise ValueError("Duplicate team IDs")

    match_ids = {
        match.match_id
        for match in matches
    }

    if len(match_ids) != len(matches):
        raise ValueError("Duplicate match IDs")

    for match in matches:

        if match.league_id != league_id:

            raise ValueError(
                f"Incorrect league for match {match.match_id}"
            )

        if match.season != season:

            raise ValueError(
                f"Incorrect season for match {match.match_id}"
            )

        if match.home_team_id == match.away_team_id:

            raise ValueError(
                f"Identical teams in match {match.match_id}"
            )

        if match.home_team_id not in team_ids:

            raise ValueError(
                f"Unknown home team in match {match.match_id}"
            )

        if match.away_team_id not in team_ids:

            raise ValueError(
                f"Unknown away team in match {match.match_id}"
            )

        if (
            match.kickoff.tzinfo is None
            or match.kickoff.utcoffset() is None
        ):

            raise ValueError(
                f"Timezone missing for match {match.match_id}"
            )


def validate_detailed_match(
    original: Match,
    detailed: Match,
) -> None:
    """Ensure detailed data belongs to the original fixture."""

    identity_fields = (
        "match_id",
        "league_id",
        "season",
        "home_team_id",
        "away_team_id",
    )

    for field in identity_fields:

        if getattr(original, field) != getattr(detailed, field):

            raise ValueError(
                f"Detailed fixture mismatch: "
                f"{original.match_id}, field={field}"
            )

    for stats, team_id in (
        (detailed.home_stats, detailed.home_team_id),
        (detailed.away_stats, detailed.away_team_id),
    ):

        if stats is None:
            continue

        if stats.match_id != detailed.match_id:

            raise ValueError(
                "Statistics contain incorrect match ID"
            )

        if stats.team_id != team_id:

            raise ValueError(
                "Statistics contain incorrect team ID"
            )