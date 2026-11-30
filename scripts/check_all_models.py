from src.models.league import League
from src.models.season import Season
from src.models.league_season import LeagueSeason
from src.models.team_season import TeamSeason
from src.models.team import Team
from src.models.match import Match
from src.storage.json_store import load_json


def main():

    league_id = 42
    year = 2025

    league_data = load_json(f"leagues/{league_id}.json")
    team_data = load_json(f"teams/{league_id}/{year}.json")
    match_data = load_json(f"matches/{league_id}/{year}.json")

    league_record = league_data["response"][0]

    league = League.from_json(league_record)

    season = Season(year=year)

    season_record = next(
        s for s in league_record["seasons"]
        if s["year"] == year
    )

    league_season = LeagueSeason.from_json(
        league_id,
        season_record,
    )

    teams = [
        Team.from_json(record)
        for record in team_data["response"]
    ]

    team_seasons = [
        TeamSeason.from_json(league_id, year, record)
        for record in team_data["response"]
    ]

    matches = [
        Match.from_json(record)
        for record in match_data["response"]
    ]

    print(f"League: {league}")
    print(f"Season: {season}")
    print(f"Start date: {league_season.start_date}")
    print(f"End date: {league_season.end_date}")
    print(f"Duration: {league_season.duration_days} days")
    print(f"Current season: {league_season.current}")

    print("\nObject counts:")

    print(f"Leagues: 1")
    print(f"Seasons: 1")
    print(f"League seasons: 1")
    print(f"Teams: {len(teams)}")
    print(f"Team seasons: {len(team_seasons)}")
    print(f"Matches: {len(matches)}")

    print("\nRelationship validation:")

    team_ids = {team.team_id for team in teams}

    match_team_ids = {
        team_id
        for match in matches
        for team_id in (
            match.home_team_id,
            match.away_team_id,
        )
    }

    membership_team_ids = {
        membership.team_id
        for membership in team_seasons
    }

    print(
        "Missing match teams:",
        match_team_ids - team_ids,
    )

    print(
        "Missing team memberships:",
        team_ids - membership_team_ids,
    )

    print(
        "Unexpected team memberships:",
        membership_team_ids - team_ids,
    )

    print(
        "Matches with incorrect league or season:",
        sum(
            match.league_id != league_id
            or match.season != year
            for match in matches
        ),
    )


if __name__ == "__main__":
    main()