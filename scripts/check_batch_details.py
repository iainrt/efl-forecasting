from src.api.client import APIFootballClient
from src.api.matches import get_match_details
from src.models.match import Match
from src.storage.json_store import load_json, save_json


def main():

    fixtures = load_json(
        "matches/42/2025.json"
    )["response"]

    completed = [
        fixture
        for fixture in fixtures
        if fixture["fixture"]["status"]["short"] == "FT"
    ]

    selected = completed[:20]

    match_ids = [
        fixture["fixture"]["id"]
        for fixture in selected
    ]

    client = APIFootballClient()

    try:
        details = get_match_details(
            client,
            match_ids,
        )

        filepath = save_json(
            details,
            "match_details/42/2025/sample_batch.json",
        )

        print(f"Saved to: {filepath}")
        print(f"Fixtures requested: {len(match_ids)}")
        print(f"Fixtures returned: {details['results']}")
        print(f"Pagination: {details['paging']}")

        matches = [
            Match.from_json(record)
            for record in details["response"]
        ]

        requested_ids = set(match_ids)

        returned_ids = {
            match.match_id
            for match in matches
        }

        print(
            "Missing fixture IDs:",
            requested_ids - returned_ids,
        )

        print(
            "Unexpected fixture IDs:",
            returned_ids - requested_ids,
        )

        print(
            "Duplicate fixtures:",
            len(matches) - len(returned_ids),
        )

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

        print(f"\nFixtures with both team stats: {both_stats}")
        print(f"Fixtures with both xG values: {both_xg}")

        print("\nFixture details:")

        for match in matches:

            print(
                f"{match.match_id} | "
                f"Score: {match.home_goals}-"
                f"{match.away_goals} | "
                f"xG: {match.home_xg} - "
                f"{match.away_xg}"
            )

    finally:
        client.close()


if __name__ == "__main__":
    main()