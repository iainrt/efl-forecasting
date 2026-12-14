import csv
from collections import Counter

from src.analysis.coverage import calculate_coverage
from src.config import DATA_DIR
from src.database.engine import engine
from src.database.session import SessionLocal
from src.models.match import Match
from src.repositories import (
    LeagueSeasonRepository,
    MatchRepository,
    TeamSeasonRepository,
)
from src.storage.json_store import load_json


LEAGUE_ID = 42
SEASON = 2025


def write_coverage_report(
    matches: list[Match],
) -> None:

    report_dir = DATA_DIR / "reports"

    report_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    filepath = (
        report_dir
        / "league_two_2025_full_statistic_coverage.csv"
    )

    with filepath.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "league_id",
                "season",
                "statistic",
                "available",
                "possible",
                "coverage_pct",
            ],
        )

        writer.writeheader()

        for coverage in calculate_coverage(matches):

            writer.writerow({
                "league_id": LEAGUE_ID,
                "season": SEASON,
                "statistic": coverage.statistic,
                "available": coverage.available,
                "possible": coverage.possible,
                "coverage_pct": (
                    round(coverage.percentage, 2)
                    if coverage.percentage is not None
                    else None
                ),
            })

    print(f"\nCoverage report: {filepath}")


def main():

    raw_data = load_json(
        f"matches/{LEAGUE_ID}/{SEASON}.json"
    )

    raw_matches = [
        Match.from_json(record)
        for record in raw_data["response"]
    ]

    raw_by_id = {
        match.match_id: match
        for match in raw_matches
    }

    try:

        with SessionLocal() as session:

            league_season = (
                LeagueSeasonRepository(session)
                .get_league_season(
                    LEAGUE_ID,
                    SEASON,
                )
            )

            teams = (
                TeamSeasonRepository(session)
                .get_teams(
                    LEAGUE_ID,
                    SEASON,
                )
            )

            matches = (
                MatchRepository(session)
                .get_by_league_season(
                    LEAGUE_ID,
                    SEASON,
                    include_statistics=True,
                )
            )

        assert league_season is not None

        db_by_id = {
            match.match_id: match
            for match in matches
        }

        assert len(raw_by_id) == len(raw_matches)

        assert len(db_by_id) == len(matches)

        assert set(raw_by_id) == set(db_by_id), (
            "Database fixture IDs do not match raw data"
        )

        # Compare all basic fixture fields.

        for match in matches:

            original = raw_by_id[match.match_id]

            original_values = original.to_dict()

            database_values = match.to_dict()

            for values in (
                original_values,
                database_values,
            ):

                values.pop("home_stats", None)
                values.pop("away_stats", None)

            assert original_values == database_values, (
                f"Fixture mismatch: {match.match_id}"
            )

        regular_matches = [
            match
            for match in matches
            if match.is_regular_season
        ]

        finished_regular_matches = [
            match
            for match in regular_matches
            if match.has_result
        ]

        finished_matches = [
            match
            for match in matches
            if match.has_result
        ]

        playoff_matches = [
            match
            for match in matches
            if not match.is_regular_season
        ]

        statistics_count = sum(
            stats is not None
            for match in matches
            for stats in (
                match.home_stats,
                match.away_stats,
            )
        )

        both_stats = sum(
            match.home_stats is not None
            and match.away_stats is not None
            for match in finished_regular_matches
        )

        both_xg = sum(
            match.home_xg is not None
            and match.away_xg is not None
            for match in finished_regular_matches
        )

        print("\nLeague Two 2025/26")
        print("=" * 50)

        print(f"Teams: {len(teams)}")
        print(f"Total fixtures: {len(matches)}")

        print(
            f"Regular-season fixtures: "
            f"{len(regular_matches)}"
        )

        print(
            f"Completed regular-season fixtures: "
            f"{len(finished_regular_matches)}"
        )

        print(
            f"Other fixtures: "
            f"{len(playoff_matches)}"
        )

        print(
            f"Completed fixtures: "
            f"{len(finished_matches)}"
        )

        print(
            f"Team statistics records: "
            f"{statistics_count}"
        )

        print("\nFixture statuses:")

        for status, count in sorted(
            Counter(
                match.status
                for match in matches
            ).items()
        ):

            print(f"{status:<10}{count:>6}")

        print("\nRegular-season statistics:")

        print(f"Both team stats: {both_stats}")
        print(f"Both team xG: {both_xg}")

        if finished_regular_matches:

            denominator = len(
                finished_regular_matches
            )

            print(
                f"Both team stats coverage: "
                f"{both_stats / denominator:.2%}"
            )

            print(
                f"Both team xG coverage: "
                f"{both_xg / denominator:.2%}"
            )

        results = Counter(
            match.result
            for match in finished_regular_matches
        )

        total_goals = sum(
            match.total_goals
            for match in finished_regular_matches
        )

        print("\nRegular-season results:")

        print(f"Home wins: {results['H']}")
        print(f"Draws: {results['D']}")
        print(f"Away wins: {results['A']}")
        print(f"Total goals: {total_goals}")

        if finished_regular_matches:

            print(
                f"Goals per match: "
                f"{total_goals / len(finished_regular_matches):.2f}"
            )

        # Known sample-season expectations.

        assert len(teams) == 24
        assert len(matches) == 557
        assert len(regular_matches) == 552
        assert len(finished_regular_matches) == 552
        assert len(playoff_matches) == 5

        assert results["H"] == 232
        assert results["D"] == 137
        assert results["A"] == 183

        assert total_goals == 1423

        # Ensure enrichment has actually taken place.

        assert statistics_count > 0, (
            "No detailed statistics stored"
        )

        print("\nIndividual statistic coverage:")

        for coverage in calculate_coverage(
            finished_regular_matches
        ):

            percentage = coverage.percentage

            formatted = (
                f"{percentage:.2f}%"
                if percentage is not None
                else "Unavailable"
            )

            print(
                f"{coverage.statistic:<25}"
                f"{coverage.available:>5}/"
                f"{coverage.possible:<5}"
                f"{formatted:>12}"
            )

        write_coverage_report(
            finished_regular_matches
        )

        print("\nSeason verification successful.")

    finally:

        engine.dispose()


if __name__ == "__main__":
    main()