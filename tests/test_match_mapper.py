from datetime import datetime, timezone

import pytest

from src.database.mappers import match as mapper
from src.models.match import Match
from src.models.team_match_stats import TeamMatchStats


def make_match():

    return Match(
        match_id=1385998,
        league_id=42,
        season=2025,
        round_name="Regular Season - 1",
        kickoff=datetime(
            2025, 8, 2, 14, 0,
            tzinfo=timezone.utc,
        ),
        status="FT",
        home_team_id=1334,
        away_team_id=1842,
        referee="C. Brook",
        venue_name="Memorial Stadium",
        home_goals=0,
        away_goals=1,
        home_ht_goals=0,
        away_ht_goals=0,
        home_ft_goals=0,
        away_ft_goals=1,
        home_stats=TeamMatchStats(
            match_id=1385998,
            team_id=1334,
            total_shots=18,
            xg=3.09,
        ),
        away_stats=TeamMatchStats(
            match_id=1385998,
            team_id=1842,
            total_shots=6,
            xg=1.18,
        ),
    )


def test_match_round_trip():

    original = make_match()

    record = mapper.to_record(original)

    stats = mapper.to_stats_records(original)

    restored = mapper.to_domain(record, stats)

    assert restored == original


def test_match_statistics_count():

    original = make_match()

    stats = mapper.to_stats_records(original)

    assert len(stats) == 2


def test_match_without_statistics():

    original = make_match()

    original.home_stats = None
    original.away_stats = None

    record = mapper.to_record(original)
    stats = mapper.to_stats_records(original)

    assert stats == []
    assert mapper.to_domain(record) == original


def test_match_partial_statistics():

    original = make_match()

    original.away_stats = None

    record = mapper.to_record(original)
    stats = mapper.to_stats_records(original)

    assert len(stats) == 1

    assert mapper.to_domain(record, stats) == original


def test_reversed_statistics_order():

    original = make_match()

    record = mapper.to_record(original)

    stats = mapper.to_stats_records(original)

    restored = mapper.to_domain(
        record,
        reversed(stats),
    )

    assert restored == original


def test_incorrect_match_id():

    original = make_match()

    original.home_stats.match_id = 999

    with pytest.raises(
        ValueError,
        match="different match",
    ):
        mapper.to_stats_records(original)


def test_incorrect_team_id():

    original = make_match()

    original.home_stats.team_id = 999

    with pytest.raises(
        ValueError,
        match="incorrect team",
    ):
        mapper.to_stats_records(original)


def test_duplicate_statistics():

    original = make_match()

    record = mapper.to_record(original)
    stats = mapper.to_stats_records(original)

    with pytest.raises(
        ValueError,
        match="Duplicate",
    ):
        mapper.to_domain(
            record,
            [stats[0], stats[0]],
        )


def test_non_participating_team():

    original = make_match()

    record = mapper.to_record(original)
    stats = mapper.to_stats_records(original)

    stats[0].team_id = 999

    with pytest.raises(
        ValueError,
        match="non-participating team",
    ):
        mapper.to_domain(record, stats)


def test_restore_incorrect_match_id():

    original = make_match()

    record = mapper.to_record(original)
    stats = mapper.to_stats_records(original)

    stats[0].match_id = 999

    with pytest.raises(
        ValueError,
        match="different match",
    ):
        mapper.to_domain(record, stats)


def test_derived_match_properties():

    original = make_match()

    restored = mapper.to_domain(
        mapper.to_record(original),
        mapper.to_stats_records(original),
    )

    assert restored.result == "A"
    assert restored.home_points == 0
    assert restored.away_points == 3

    assert restored.total_xg == pytest.approx(4.27)

    assert restored.xg_difference == pytest.approx(1.91)