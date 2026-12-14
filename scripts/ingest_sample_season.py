import argparse
from dataclasses import asdict
from time import perf_counter

from src.api.client import APIFootballClient
from src.database.engine import engine
from src.ingestion.season import SeasonIngestionService


LEAGUE_ID = 42
SEASON = 2025


def main():

    parser = argparse.ArgumentParser(
        description="Ingest League Two 2025/26"
    )

    parser.add_argument(
        "--basic-only",
        action="store_true",
        help="Skip detailed fixture statistics",
    )

    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Download fresh API responses",
    )

    args = parser.parse_args()

    started = perf_counter()

    client = APIFootballClient()

    try:

        service = SeasonIngestionService(client)

        result = service.ingest(
            league_id=LEAGUE_ID,
            season=SEASON,
            include_statistics=not args.basic_only,
            refresh=args.refresh,
        )

        print("\nIngestion summary")
        print("-" * 55)

        for name, value in asdict(result).items():

            print(
                f"{name:<42}{value:>8}"
            )

        elapsed = perf_counter() - started

        print(
            f"\nElapsed time: {elapsed:.2f} seconds"
        )

        print("Ingestion completed successfully.")

    finally:

        client.close()

        engine.dispose()


if __name__ == "__main__":
    main()