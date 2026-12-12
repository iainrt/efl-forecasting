from datetime import date

from src.database.engine import engine
from src.database.session import SessionLocal
from src.models.league import League
from src.models.league_season import LeagueSeason
from src.models.match import Match
from src.models.season import Season
from src.models.team import Team
from src.models.team_season import TeamSeason
from src.repositories import (
    LeagueRepository,
    LeagueSeasonRepository,
    MatchRepository,
    SeasonRepository,
    TeamRepository,
    TeamMatchStatsRepository,
    TeamSeasonRepository,
)
from src.storage.json_store import load_json


def main():

    fixtures = load_json(
        "matches/42/2025.json"
    )

    teams = load_json(
        "teams/42/2025.json"
    )

    statistics = load_json(
        "statistics/1385998.json"
    )

    fixture = next(
        record
        for record in fixtures["response"]
        if record["fixture"]["id"] == 1385998
    )

    detailed_fixture = {
        **fixture,
        "statistics": statistics["response"],
    }

    match = Match.from_json(
        detailed_fixture
    )

    team_ids = {
        match.home_team_id,
        match.away_team_id,
    }

    selected_teams = [
        Team.from_json(record)
        for record in teams["response"]
        if record["team"]["id"] in team_ids
    ]

    assert len(selected_teams) == 2

    try:

        with SessionLocal() as session:

            transaction = session.begin()

            try:

                leagues = LeagueRepository(session)
                seasons = SeasonRepository(session)

                league_seasons = (
                    LeagueSeasonRepository(session)
                )

                team_repository = TeamRepository(session)

                memberships = TeamSeasonRepository(session)

                matches = MatchRepository(session)

                stats = TeamMatchStatsRepository(session)

                repositories = {
                    "leagues": leagues,
                    "seasons": seasons,
                    "league_seasons": league_seasons,
                    "teams": team_repository,
                    "team_seasons": memberships,
                    "matches": matches,
                    "team_match_stats": stats,
                }

                initial_counts = {
                    name: repository.count()
                    for name, repository in repositories.items()
                }

                if any(initial_counts.values()):

                    raise RuntimeError(
                        "This exercise requires empty football tables"
                    )

                # Insert reference data.

                leagues.save(
                    League(
                        league_id=42,
                        name="League Two",
                        competition_type="League",
                        country="England",
                        country_code="GB-ENG",
                    )
                )

                seasons.save(
                    Season(year=2025)
                )

                league_seasons.save(
                    LeagueSeason(
                        league_id=42,
                        season=2025,
                        start_date=date(2025, 8, 2),
                        end_date=date(2026, 5, 25),
                        current=False,
                    )
                )

                team_repository.save_many(
                    selected_teams
                )

                memberships.save_many(
                    TeamSeason(
                        team_id=team.team_id,
                        league_id=42,
                        season=2025,
                    )
                    for team in selected_teams
                )

                print("Reference data inserted.")

                # Insert the fixture and statistics.

                matches.save(match)

                print("\nInitial insert:")

                print(f"Matches: {matches.count()}")
                print(f"Statistics: {stats.count()}")

                assert matches.count() == 1
                assert stats.count() == 2

                # Repeat the same operation.

                matches.save(match)

                print("\nRepeated insert:")

                print(f"Matches: {matches.count()}")
                print(f"Statistics: {stats.count()}")

                assert matches.count() == 1
                assert stats.count() == 2

                # Retrieve the complete domain object.

                restored = matches.get_match(
                    match.match_id
                )

                assert restored == match

                print("\nRestored match:")
                print(restored)

                print(f"Home xG: {restored.home_xg}")
                print(f"Away xG: {restored.away_xg}")

                # Test preservation of existing statistics.

                assert match.home_stats is not None

                original_xg = match.home_stats.xg

                match.home_stats.xg = None

                matches.save(match)

                restored = matches.get_match(
                    match.match_id
                )

                assert restored.home_xg == original_xg

                print("\nMissing incoming xG:")
                print(f"Preserved xG: {restored.home_xg}")

                # Confirm zero is a valid update.

                match.home_stats.xg = 0.0

                matches.save(match)

                restored = matches.get_match(
                    match.match_id
                )

                assert restored.home_xg == 0.0

                print("\nIncoming xG of zero:")
                print(f"Updated xG: {restored.home_xg}")

                # Restore the original statistic.

                match.home_stats.xg = original_xg

                matches.save(match)

                # Save a basic fixture without statistics.

                basic_match = Match.from_json(
                    fixture
                )

                matches.save(
                    basic_match,
                    include_statistics=False,
                )

                assert stats.count() == 2

                restored = matches.get_match(
                    match.match_id
                )

                assert restored == match

                print("\nBasic fixture refresh:")
                print("Existing statistics preserved.")

                # Test joined team query.

                league_teams = memberships.get_teams(
                    league_id=42,
                    season=2025,
                )

                print("\nLeague teams:")

                for team in league_teams:

                    print(team.name)

                assert len(league_teams) == 2

                # Test league-season fixture query.

                league_matches = (
                    matches.get_by_league_season(
                        league_id=42,
                        season=2025,
                        regular_season_only=True,
                        finished_only=True,
                        include_statistics=True,
                    )
                )

                assert league_matches == [match]

                print("\nLeague-season query successful.")

                print("\nTemporary transaction row counts:")

                for name, repository in repositories.items():

                    print(
                        f"{name:<22}"
                        f"{repository.count():>5}"
                    )

                print("\nAll repository checks passed.")

            finally:

                transaction.rollback()

                print("\nTransaction rolled back.")

        # Confirm no permanent changes remain.

        with SessionLocal() as session:

            assert TeamRepository(session).count() == 0

            assert MatchRepository(session).count() == 0

            assert (
                TeamMatchStatsRepository(session).count()
                == 0
            )

        print("No football data permanently inserted.")

    finally:

        engine.dispose()


if __name__ == "__main__":
    main()