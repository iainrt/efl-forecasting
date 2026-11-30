from sqlalchemy import CheckConstraint, inspect

from src.database.base import Base
from src.database.models import TeamRecord


def test_team_record_table_name():

    assert TeamRecord.__tablename__ == "teams"


def test_team_record_registered():

    assert "teams" in Base.metadata.tables


def test_team_record_primary_key():

    table = TeamRecord.__table__

    assert list(table.primary_key.columns.keys()) == [
        "team_id"
    ]

    assert table.c.team_id.autoincrement is False


def test_team_record_required_columns():

    columns = TeamRecord.__table__.columns

    for name in (
        "team_id",
        "name",
        "country",
        "national",
    ):
        assert columns[name].nullable is False


def test_team_record_optional_columns():

    columns = TeamRecord.__table__.columns

    for name in (
        "code",
        "founded",
        "logo",
    ):
        assert columns[name].nullable is True


def test_team_record_founded_constraint():

    constraints = [
        constraint
        for constraint in TeamRecord.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert any(
        constraint.name == "ck_teams_founded_positive"
        for constraint in constraints
    )


def test_team_record_transient():

    record = TeamRecord(
        team_id=1334,
        name="Bristol Rovers",
        country="England",
        national=False,
    )

    assert inspect(record).transient is True