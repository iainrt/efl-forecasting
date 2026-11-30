from collections import Counter

from src.models.match import Match
from src.models.team import Team
from src.storage.json_store import load_json


def main():

    team_data = load_json("teams/42/2025.json")
    match_data = load_json("matches/42/2025.json")

    teams = {
        record["team"]["id"]: Team.from_json(record)
        for record in team_data["response"]
    }

    matches = [
        Match.from_json(record)
        for record in match_data["response"]
    ]

    regular_matches = [
        match for match in matches
        if match.is_regular_season
    ]

    completed_matches = [
        match for match in regular_matches
        if match.has_result
    ]

    print(f"Match objects created: {len(matches)}")
    print(f"Unique match IDs: {len({m.match_id for m in matches})}")
    print(f"Regular season matches: {len(regular_matches)}")
    print(f"Non-regular season matches: {len(matches) - len(regular_matches)}")
    print(f"Completed regular season matches: {len(completed_matches)}")

    print("\nMatch statuses:")
    for status, count in Counter(m.status for m in matches).items():
        print(f"{status}: {count}")

    print("\nRegular season statistics:")

    total_goals = sum(m.total_goals for m in completed_matches)

    print(f"Total goals: {total_goals}")

    if completed_matches:
        print(
            f"Average goals per match: "
            f"{total_goals / len(completed_matches):.2f}"
        )

    results = Counter(m.result for m in completed_matches)

    print(f"Home wins: {results['H']}")
    print(f"Draws: {results['D']}")
    print(f"Away wins: {results['A']}")

    print("\nFirst 12 fixtures:")

    for match in sorted(matches, key=lambda m: m.kickoff)[:12]:

        home = teams[match.home_team_id]
        away = teams[match.away_team_id]

        print(
            f"{home.name:<25} "
            f"{match.home_goals}-{match.away_goals} "
            f"{away.name}"
        )


if __name__ == "__main__":
    main()