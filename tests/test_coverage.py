from datetime import datetime, timedelta, timezone

import pytest

from src.analysis.coverage import (
    STATISTIC_FIELDS,
    calculate_coverage,
    select_sample,
)
from src.models.match import Match
from src.models.team_match_stats import TeamMatchStats


def make_match(
    match_id: int,
    *,
    status: str = "FT",
    round_name: str = "Regular Season - 1",
) -> Match:

    return Match(
        match_id=match_id,
        league_id=42,
        season=2025,
        round_name=round_name,
        kickoff=(
            datetime(
                2025, 8, 2,
                tzinfo=timezone.utc,
            )
            + timedelta(days=match_id)
        ),
        status=status,
        home_team_id=1334,
        away_team_id=1842,
        home_goals=1,
        away_goals=0,
    )


def test_statistic_fields():

    assert len(STATISTIC_FIELDS) == 18
    assert "xg" in STATISTIC_FIELDS
    assert "match_id" not in STATISTIC_FIELDS
    assert "team_id" not in STATISTIC_FIELDS


def test_sample_size():

    matches = [
        make_match(i)
        for i in range(100)
    ]

    sample = select_sample(matches, 20)

    assert len(sample) == 20

    assert len({
        match.match_id for match in sample
    }) == 20


def test_sample_covers_season():

    matches = [
        make_match(i)
        for i in range(100)
    ]

    sample = select_sample(matches, 20)

    assert sample[0].match_id == 0
    assert sample[-1].match_id == 99


def test_sample_small_dataset():

    matches = [
        make_match(i)
        for i in range(5)
    ]

    assert len(
        select_sample(matches, 20)
    ) == 5


def test_sample_excludes_unplayed_and_playoffs():

    matches = [
        make_match(1),
        make_match(2, status="NS"),
        make_match(3, round_name="Final"),
    ]

    sample = select_sample(matches, 20)

    assert len(sample) == 1
    assert sample[0].match_id == 1


def test_sample_empty():

    assert select_sample([], 20) == []


def test_sample_invalid_size():

    with pytest.raises(ValueError):
        select_sample([], 0)


def test_sample_single_fixture():

    matches = [
        make_match(i)
        for i in range(5)
    ]

    sample = select_sample(matches, 1)

    assert sample[0].match_id == 2


def test_coverage_missing_values():

    match = make_match(1)

    match.home_stats = TeamMatchStats(
        match_id=1,
        team_id=1334,
        xg=0.0,
        total_shots=10,
    )

    coverage = {
        result.statistic: result
        for result in calculate_coverage([match])
    }

    assert coverage["xg"].available == 1
    assert coverage["xg"].possible == 2
    assert coverage["xg"].percentage == 50.0

    assert coverage["total_shots"].percentage == 50.0
    assert coverage["possession"].percentage == 0.0


def test_coverage_empty_dataset():

    coverage = calculate_coverage([])

    assert len(coverage) == 18

    for result in coverage:

        assert result.available == 0
        assert result.possible == 0
        assert result.percentage is None


def test_complete_coverage():

    match = make_match(1)

    match.home_stats = TeamMatchStats(
        match_id=1,
        team_id=1334,
        xg=1.5,
    )

    match.away_stats = TeamMatchStats(
        match_id=1,
        team_id=1842,
        xg=0.5,
    )

    coverage = {
        result.statistic: result
        for result in calculate_coverage([match])
    }

    assert coverage["xg"].percentage == 100.0