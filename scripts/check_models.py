from src.models.team import Team
from src.storage.json_store import load_json


def main():

    data = load_json("teams/42/2025.json")

    teams = [
        Team.from_json(record)
        for record in data["response"]
    ]

    print(f"Team objects created: {len(teams)}")
    print(f"Unique team IDs: {len({team.team_id for team in teams})}")

    print()

    print(f"{'ID':>6} | {'Team':<30} | {'Founded':>7}")
    print("-" * 50)

    for team in sorted(teams, key=lambda team: team.name):

        founded = (
            str(team.founded)
            if team.founded is not None
            else "Unknown"
        )

        print(
            f"{team.team_id:>6} | "
            f"{team.name:<30} | "
            f"{founded:>7}"
        )

    print("\nSample Team dictionary:")
    print(teams[0].to_dict())


if __name__ == "__main__":
    main()
    