from dataclasses import fields

from src.models.match import Match
from src.models.team_match_stats import TeamMatchStats
from src.storage.json_store import load_json


def main():

    match_id = 1385998

    matches_data = load_json(
        "matches/42/2025.json"
    )

    statistics_data = load_json(
        f"statistics/{match_id}.json"
    )

    match_data = next(
        record
        for record in matches_data["response"]
        if record["fixture"]["id"] == match_id
    )

    enriched_match_data = {
        **match_data,
        "statistics": statistics_data["response"],
    }

    match = Match.from_json(enriched_match_data)

    home_name = match_data["teams"]["home"]["name"]
    away_name = match_data["teams"]["away"]["name"]

    print(
        f"\n{home_name} {match.home_goals}-"
        f"{match.away_goals} {away_name}"
    )

    print()

    print(
        f"{'Statistic':<25}"
        f"{home_name:>20}"
        f"{away_name:>20}"
    )

    print("-" * 65)

    for field in fields(TeamMatchStats):

        if field.name in {"match_id", "team_id"}:
            continue

        home_value = getattr(
            match.home_stats,
            field.name,
            None,
        )

        away_value = getattr(
            match.away_stats,
            field.name,
            None,
        )

        print(
            f"{field.name:<25}"
            f"{str(home_value):>20}"
            f"{str(away_value):>20}"
        )

    print("\nDerived statistics:")

    print(f"Total xG: {match.total_xg}")
    print(f"xG difference: {match.xg_difference}")

    print(
        "Home goals minus xG:",
        match.home_goals_minus_xg,
    )

    print(
        "Away goals minus xG:",
        match.away_goals_minus_xg,
    )

    print("\nCalculated pass accuracy:")

    for team_name, stats in (
        (home_name, match.home_stats),
        (away_name, match.away_stats),
    ):

        if stats is None:
            continue

        calculated = stats.calculated_pass_accuracy

        formatted = (
            f"{calculated:.2f}%"
            if calculated is not None
            else "Unavailable"
        )

        print(
            f"{team_name}: "
            f"API={stats.pass_accuracy}, "
            f"Calculated={formatted}"
        )


if __name__ == "__main__":
    main()