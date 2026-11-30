from src.database.mappers.team import (
    to_domain,
    to_record,
)
from src.database.models import TeamRecord
from src.models.team import Team


def make_team() -> Team:

    return Team(
        team_id=1334,
        name="Bristol Rovers",
        country="England",
        national=False,
        code="BRI",
        founded=1883,
        logo="https://example.com/team.png",
    )


def test_team_to_record():

    team = make_team()

    record = to_record(team)

    assert isinstance(record, TeamRecord)

    for name, value in team.to_dict().items():

        assert getattr(record, name) == value


def test_record_to_team():

    record = TeamRecord(
        team_id=1334,
        name="Bristol Rovers",
        country="England",
        national=False,
        code="BRI",
        founded=1883,
        logo="https://example.com/team.png",
    )

    team = to_domain(record)

    assert isinstance(team, Team)
    assert team == make_team()


def test_team_round_trip():

    original = make_team()

    restored = to_domain(
        to_record(original)
    )

    assert restored == original
    assert restored is not original


def test_team_mapping_optional_values():

    original = Team(
        team_id=1334,
        name="Bristol Rovers",
        country="England",
        national=False,
    )

    record = to_record(original)

    assert record.code is None
    assert record.founded is None
    assert record.logo is None

    assert to_domain(record) == original