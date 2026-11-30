import json

from src.api.client import APIFootballClient
from src.api.matches import (
    get_match_statistics,
    get_match_details,
)
from src.storage.json_store import save_json


def main():

    client = APIFootballClient()
    match_id = 1385998

    try:
        statistics = get_match_statistics(
            client,
            match_id,
        )

        filepath = save_json(
            statistics,
            f"statistics/{match_id}.json",
        )

        print(f"Statistics saved to: {filepath}")

        print("\nFixture statistics:")

        print(
            json.dumps(
                statistics["response"],
                indent=4,
            )
        )

        details = get_match_details(
            client,
            [match_id],
        )

        print("\nDetailed fixture statistics:")

        for record in details["response"]:
            print(
                json.dumps(
                    record.get("statistics"),
                    indent=4,
                )
            )

    finally:
        client.close()


if __name__ == "__main__":
    main()