from src.database.mappers import match as mapper
from src.models.match import Match
from src.storage.json_store import load_json


def main():

    fixtures = load_json(
        "matches/42/2025.json"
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

    original = Match.from_json(
        detailed_fixture
    )

    record = mapper.to_record(original)

    stats_records = mapper.to_stats_records(
        original
    )

    restored = mapper.to_domain(
        record,
        stats_records,
    )

    print("Original domain object:")
    print(original)

    print("\nORM match record:")
    print(repr(record))

    print("\nORM statistics records:")

    for stats in stats_records:

        print(repr(stats))
        print(f"  Total shots: {stats.total_shots}")
        print(f"  xG: {stats.xg}")

    print("\nRestored domain object:")
    print(restored)

    print("\nDerived statistics:")
    print(f"Result: {restored.result}")
    print(f"Home points: {restored.home_points}")
    print(f"Away points: {restored.away_points}")
    print(f"Total xG: {restored.total_xg:.2f}")
    print(f"xG difference: {restored.xg_difference:.2f}")

    print(
        "\nRound-trip successful:",
        restored == original,
    )

    assert restored == original

    print("\nNo database records were created.")


if __name__ == "__main__":
    main()