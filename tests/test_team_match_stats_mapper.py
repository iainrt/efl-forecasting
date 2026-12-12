from src.database.mappers import (
    team_match_stats as mapper,
)
from src.models.team_match_stats import TeamMatchStats


def make_stats():

    return TeamMatchStats(
        match_id=1385998,
        team_id=1334,
        shots_on_target=2,
        shots_off_target=10,
        total_shots=18,
        blocked_shots=6,
        shots_inside_box=16,
        shots_outside_box=2,
        fouls=10,
        corners=13,
        offsides=0,
        possession=59.0,
        yellow_cards=1,
        red_cards=None,
        goalkeeper_saves=1,
        total_passes=341,
        accurate_passes=216,
        pass_accuracy=63.0,
        xg=3.09,
        goals_prevented=-0.5,
    )


def test_all_statistics_mapped():

    original = make_stats()

    record = mapper.to_record(original)

    for name, value in original.to_dict().items():

        assert getattr(record, name) == value


def test_statistics_round_trip():

    original = make_stats()

    restored = mapper.to_domain(
        mapper.to_record(original)
    )

    assert restored == original


def test_missing_statistics_preserved():

    original = TeamMatchStats(
        match_id=1385998,
        team_id=1334,
    )

    restored = mapper.to_domain(
        mapper.to_record(original)
    )

    assert restored == original
    assert restored.xg is None
    assert restored.red_cards is None


def test_zero_statistics_preserved():

    original = TeamMatchStats(
        match_id=1385998,
        team_id=1334,
        red_cards=0,
        xg=0.0,
    )

    restored = mapper.to_domain(
        mapper.to_record(original)
    )

    assert restored.red_cards == 0
    assert restored.xg == 0.0


def test_calculated_properties_restored():

    original = make_stats()

    restored = mapper.to_domain(
        mapper.to_record(original)
    )

    assert (
        restored.calculated_pass_accuracy
        == original.calculated_pass_accuracy
    )

    assert (
        restored.xg_per_shot
        == original.xg_per_shot
    )