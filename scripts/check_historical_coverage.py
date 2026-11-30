import csv

from src.analysis.coverage import (
    calculate_coverage,
    select_sample,
)
from src.api.client import APIFootballClient
from src.api.fixture_details import (
    get_cached_match_details,
)
from src.api.matches import get_matches
from src.config import (
    CURRENT_SEASON,
    DATA_DIR,
    HISTORICAL_SEASONS,
    LEAGUES,
)
from src.models.match import Match
from src.storage.json_store import (
    load_json,
    save_json,
)


SAMPLE_SIZE = 20

REPORT_DIR = DATA_DIR / "reports"


def load_season_fixtures(
    client: APIFootballClient,
    league_id: int,
    season: int,
) -> list[Match]:

    filename = (
        f"matches/{league_id}/{season}.json"
    )

    try:

        if season == CURRENT_SEASON:
            raise FileNotFoundError

        data = load_json(filename)

    except FileNotFoundError:

        data = get_matches(
            client,
            league_id,
            season,
        )

        if data["paging"]["total"] != 1:
            raise ValueError(
                "Fixture pagination not yet supported"
            )

        save_json(data, filename)

    if data["paging"]["total"] != 1:
        raise ValueError(
            "Cached fixture list is incomplete"
        )

    matches = [
        Match.from_json(record)
        for record in data["response"]
    ]

    if len(matches) != len({
        match.match_id for match in matches
    }):
        raise ValueError("Duplicate season fixtures")

    if any(
        match.league_id != league_id
        or match.season != season
        for match in matches
    ):
        raise ValueError(
            "Incorrect league or season in fixtures"
        )

    return matches


def write_csv(
    filename: str,
    rows: list[dict],
    fieldnames: list[str],
) -> None:

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    filepath = REPORT_DIR / filename

    with filepath.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"Report saved to: {filepath}")


def main():

    client = APIFootballClient()

    seasons = [
        *HISTORICAL_SEASONS,
        CURRENT_SEASON,
    ]

    summary_rows = []
    coverage_rows = []

    try:

        for league_name, league_id in LEAGUES.items():

            for season in seasons:

                print(
                    f"\n{league_name} | {season}"
                )

                fixtures = load_season_fixtures(
                    client,
                    league_id,
                    season,
                )

                sample = select_sample(
                    fixtures,
                    SAMPLE_SIZE,
                )

                match_ids = [
                    match.match_id
                    for match in sample
                ]

                if match_ids:

                    details = get_cached_match_details(
                        client,
                        league_id,
                        season,
                        match_ids,
                    )

                else:
                    details = []

                matches = [
                    Match.from_json(record)
                    for record in details
                ]

                both_stats = sum(
                    match.home_stats is not None
                    and match.away_stats is not None
                    for match in matches
                )

                both_xg = sum(
                    match.home_xg is not None
                    and match.away_xg is not None
                    for match in matches
                )

                summary_rows.append({
                    "league": league_name,
                    "league_id": league_id,
                    "season": season,
                    "total_fixtures": len(fixtures),
                    "sample_size": len(matches),
                    "both_team_stats": both_stats,
                    "both_team_xg": both_xg,
                    "both_team_xg_pct": (
                        round(
                            both_xg / len(matches) * 100,
                            2,
                        )
                        if matches else None
                    ),
                })

                print(
                    f"Sampled fixtures: {len(matches)}"
                )

                print(
                    f"Both team stats: {both_stats}"
                )

                print(
                    f"Both team xG: {both_xg}"
                )

                for coverage in calculate_coverage(
                    matches
                ):

                    coverage_rows.append({
                        "league": league_name,
                        "league_id": league_id,
                        "season": season,
                        "statistic": coverage.statistic,
                        "available": coverage.available,
                        "possible": coverage.possible,
                        "coverage_pct": (
                            round(coverage.percentage, 2)
                            if coverage.percentage is not None
                            else None
                        ),
                    })

                write_csv(
                    "historical_coverage_summary.csv",
                    summary_rows,
                    [
                        "league",
                        "league_id",
                        "season",
                        "total_fixtures",
                        "sample_size",
                        "both_team_stats",
                        "both_team_xg",
                        "both_team_xg_pct",
                    ],
                )

                write_csv(
                    "historical_statistic_coverage.csv",
                    coverage_rows,
                    [
                        "league",
                        "league_id",
                        "season",
                        "statistic",
                        "available",
                        "possible",
                        "coverage_pct",
                    ],
                )

    finally:
        client.close()

    print("\nCoverage assessment complete.")


if __name__ == "__main__":
    main()