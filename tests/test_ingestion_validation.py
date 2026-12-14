from datetime import datetime, timezone

import pytest

from src.ingestion.season import batched
from src.ingestion.validation import (
    validate_detailed_match,
    validate_season_data,
)
from src.models.match import Match
from src.models.team import Team
from src.models.team_match_stats import TeamMatchStats


def make_teams():

    return [
        Team(
            team_id=1334,
            name="Bristol Rovers",
            country="England",
            national=False,
        ),
        Team(
            team_id=1842,
            name="Harrogate Town",
            country="England",
            national=False,
        ),
    ]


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
        home_goals=0,
        away_goals=1,
    )


def test_valid_season():

    validate_season_data(
        42,
        2025,
        make_teams(),
        [make_match()],
    )


def test_empty_teams():

    with pytest.raises(ValueError, match="No teams"):

        validate_season_data(
            42,
            2025,
            [],
            [make_match()],
        )


def test_empty_matches():

    with pytest.raises(ValueError, match="No matches"):

        validate_season_data(
            42,
            2025,
            make_teams(),
            [],
        )


def test_duplicate_teams():

    teams = make_teams()

    teams.append(teams[0])

    with pytest.raises(ValueError, match="Duplicate team"):

        validate_season_data(
            42,
            2025,
            teams,
            [make_match()],
        )


def test_duplicate_matches():

    match = make_match()

    with pytest.raises(ValueError, match="Duplicate match"):

        validate_season_data(
            42,
            2025,
            make_teams(),
            [match, match],
        )


@pytest.mark.parametrize(
    "field,value,message",
    [
        ("league_id", 41, "Incorrect league"),
        ("season", 2024, "Incorrect season"),
        ("home_team_id", 999, "Unknown home team"),
        ("away_team_id", 999, "Unknown away team"),
        ("away_team_id", 1334, "Identical teams"),
        (
            "kickoff",
            datetime(2025, 8, 2),
            "Timezone missing",
        ),
    ],
)
def test_invalid_fixture(field, value, message):

    match = make_match()

    setattr(match, field, value)

    with pytest.raises(ValueError, match=message):

        validate_season_data(
            42,
            2025,
            make_teams(),
            [match],
        )


def test_valid_detailed_match():

    validate_detailed_match(
        make_match(),
        make_match(),
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("match_id", 999),
        ("league_id", 41),
        ("season", 2024),
        ("home_team_id", 999),
        ("away_team_id", 999),
    ],
)
def test_detailed_identity_mismatch(field, value):

    detailed = make_match()

    setattr(detailed, field, value)

    with pytest.raises(
        ValueError,
        match="Detailed fixture mismatch",
    ):

        validate_detailed_match(
            make_match(),
            detailed,
        )


def test_incorrect_statistics_team():

    detailed = make_match()

    detailed.home_stats = TeamMatchStats(
        match_id=detailed.match_id,
        team_id=999,
    )

    with pytest.raises(
        ValueError,
        match="incorrect team ID",
    ):

        validate_detailed_match(
            make_match(),
            detailed,
        )


def test_incorrect_statistics_match():

    detailed = make_match()

    detailed.home_stats = TeamMatchStats(
        match_id=999,
        team_id=detailed.home_team_id,
    )

    with pytest.raises(
        ValueError,
        match="incorrect match ID",
    ):

        validate_detailed_match(
            make_match(),
            detailed,
        )


def test_missing_statistics_allowed():

    detailed = make_match()

    detailed.home_stats = None
    detailed.away_stats = None

    validate_detailed_match(
        make_match(),
        detailed,
    )


def test_batching():

    result = list(
        batched(range(5), 2)
    )

    assert result == [
        [0, 1],
        [2, 3],
        [4],
    ]


def test_exact_batch_size():

    assert list(
        batched(range(4), 2)
    ) == [
        [0, 1],
        [2, 3],
    ]


def test_empty_batch():

    assert list(batched([], 20)) == []


def test_invalid_batch_size():

    with pytest.raises(
        ValueError,
        match="Batch size",
    ):

        list(batched([1, 2], 0))