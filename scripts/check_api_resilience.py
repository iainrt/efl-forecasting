import logging

from dataclasses import asdict
from pprint import pprint

from src.api.client import APIFootballClient

from src.api.exceptions import APIFootballError


def main():

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
    )

    with APIFootballClient() as client:

        try:

            print("API retry policy:")

            pprint(asdict(client.policy))

            print("\nChecking API status...")

            status = client.get("status")

            details = status["response"]

            subscription = details["subscription"]

            usage = details["requests"]

            print(
                f"Plan: {subscription['plan']}"
            )

            print(
                f"Active: {subscription['active']}"
            )

            print(
                f"Requests used: {usage['current']}"
            )

            print(
                f"Daily allowance: "
                f"{usage['limit_day']}"
            )

            # Initialise the daily quota state
            # using the status response.

            client.rate_limits.daily_limit = (
                usage["limit_day"]
            )

            client.rate_limits.daily_remaining = max(
                0,
                usage["limit_day"]
                - usage["current"],
            )

            if not subscription["active"]:

                raise APIFootballError(
                    "API subscription is inactive"
                )

            print("\nDownloading league metadata...")

            data = client.get(
                "leagues",
                params={"id": 42},
            )

            print(
                f"League results: {data['results']}"
            )

            print("\nRate-limit state:")

            pprint(
                asdict(client.rate_limits)
            )

            print("\nRequest metrics:")

            pprint(
                asdict(client.metrics)
            )

            usage_pct = (
                client.rate_limits.daily_usage_pct
            )

            if usage_pct is not None:

                print(
                    f"\nDaily usage: "
                    f"{usage_pct:.2f}%"
                )

            print("\nAPI resilience check successful.")

        except APIFootballError:

            logging.exception(
                "API resilience check failed"
            )

            print("\nRequest metrics:")

            pprint(
                asdict(client.metrics)
            )

            raise SystemExit(1)


if __name__ == "__main__":

    main()