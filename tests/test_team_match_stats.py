import pytest

from src.models.team_match_stats import TeamMatchStats


@pytest.fixture
def stats_data():

    values = {
        "Shots on Goal": 2,
        "Shots off Goal": 10,
        "Total Shots": 18,
        "Blocked Shots": 6,
        "Shots insidebox": 16,
        "Shots outsidebox": 2,
        "Fouls": 10,
        "Corner Kicks": 13,
        "Offsides": 0,
        "Ball Possession": "59%",
        "Yellow Cards": 1,
        "Red Cards": None,
        "Goalkeeper Saves": 1,
        "Total passes": 341,
        "Passes accurate": 216,
        "Passes %": "63%",
        "expected_goals": "3.09",
        "goals_prevented": None,
    }

    return {
        "team": {
            "id": 1334,
            "name": "Bristol Rovers",
        },
        "statistics": [
            {
                "type": name,
                "value": value,
            }
            for name, value in values.items()
        ],
    }


def test_team_match_stats_from_json(stats_data):

    stats = TeamMatchStats.from_json(
        match_id=1385998,
        data=stats_data,
    )

    assert stats.match_id == 1385998
    assert stats.team_id == 1334

    assert stats.shots_on_target == 2
    assert stats.shots_off_target == 10
    assert stats.total_shots == 18
    assert stats.blocked_shots == 6
    assert stats.shots_inside_box == 16
    assert stats.shots_outside_box == 2

    assert stats.fouls == 10
    assert stats.corners == 13
    assert stats.offsides == 0
    assert stats.possession == 59.0

    assert stats.yellow_cards == 1
    assert stats.red_cards is None
    assert stats.goalkeeper_saves == 1

    assert stats.total_passes == 341
    assert stats.accurate_passes == 216
    assert stats.pass_accuracy == 63.0

    assert stats.xg == pytest.approx(3.09)
    assert stats.goals_prevented is None


def test_missing_statistics():

    stats = TeamMatchStats.from_json(
        match_id=1385998,
        data={
            "team": {"id": 1334},
            "statistics": [],
        },
    )

    assert stats.total_shots is None
    assert stats.possession is None
    assert stats.xg is None
    assert stats.red_cards is None


def test_shot_accuracy(stats_data):

    stats = TeamMatchStats.from_json(
        1385998,
        stats_data,
    )

    assert stats.shot_accuracy == pytest.approx(
        11.111111
    )


def test_xg_per_shot(stats_data):

    stats = TeamMatchStats.from_json(
        1385998,
        stats_data,
    )

    assert stats.xg_per_shot == pytest.approx(
        3.09 / 18
    )


def test_zero_shots():

    stats = TeamMatchStats(
        match_id=1385998,
        team_id=1334,
        total_shots=0,
        shots_on_target=0,
        xg=0.0,
    )

    assert stats.shot_accuracy is None
    assert stats.xg_per_shot is None


def test_negative_goals_prevented():

    stats = TeamMatchStats.from_json(
        match_id=1385998,
        data={
            "team": {"id": 1334},
            "statistics": [
                {
                    "type": "goals_prevented",
                    "value": "-0.75",
                }
            ],
        },
    )

    assert stats.goals_prevented == -0.75


def test_to_dict(stats_data):

    stats = TeamMatchStats.from_json(
        1385998,
        stats_data,
    )

    result = stats.to_dict()

    assert result["team_id"] == 1334
    assert result["total_shots"] == 18
    assert result["xg"] == pytest.approx(3.09)

    assert "shot_accuracy" not in result
    assert "xg_per_shot" not in result

@pytest.mark.parametrize(
    "total_passes, accurate_passes, expected",
    [
        (341, 216, 63.3431085),
        (245, 135, 55.1020408),
        (100, 100, 100.0),
        (100, 0, 0.0),
        (100, 50, 50.0),
        (0, 0, None),
        (None, 50, None),
        (100, None, None),
        (None, None, None),
        (100, 101, None),
        (-100, 50, None),
        (100, -1, None),
    ],
)
def test_calculated_pass_accuracy(
    total_passes,
    accurate_passes,
    expected,
):

    stats = TeamMatchStats(
        match_id=1385998,
        team_id=1334,
        total_passes=total_passes,
        accurate_passes=accurate_passes,
    )

    result = stats.calculated_pass_accuracy

    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)

def test_calculated_pass_accuracy_missing_source():

    stats = TeamMatchStats(
        match_id=1385998,
        team_id=1334,
        total_passes=200,
        accurate_passes=150,
        pass_accuracy=None,
    )

    assert stats.pass_accuracy is None

    assert stats.calculated_pass_accuracy == (
        pytest.approx(75.0)
    )


def test_calculated_pass_accuracy_not_serialised():

    stats = TeamMatchStats(
        match_id=1385998,
        team_id=1334,
        total_passes=200,
        accurate_passes=150,
        pass_accuracy=75.0,
    )

    result = stats.to_dict()

    assert result["pass_accuracy"] == 75.0
    assert "calculated_pass_accuracy" not in result