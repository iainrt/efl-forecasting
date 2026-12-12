from unittest.mock import MagicMock

import pytest

from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Session

from src.database.models.season import SeasonRecord
from src.database.models.team import TeamRecord
from src.repositories.base import BaseRepository


def make_repository(model=TeamRecord):

    session = MagicMock(spec=Session)

    repository = BaseRepository(
        session,
        model,
    )

    return repository, session


def compile_statement(session):

    statement = session.execute.call_args.args[0]

    return str(
        statement.compile(
            dialect=postgresql.dialect()
        )
    )


def test_get_by_primary_key():

    repository, session = make_repository()

    repository.get(1334)

    session.get.assert_called_once_with(
        TeamRecord,
        1334,
    )


def test_count():

    repository, session = make_repository()

    session.execute.return_value.scalar_one.return_value = 24

    assert repository.count() == 24


def test_upsert_generates_conflict_update():

    repository, session = make_repository()

    repository.upsert(
        {
            "team_id": 1334,
            "name": "Bristol Rovers",
        },
        conflict_columns=("team_id",),
    )

    sql = compile_statement(session)

    assert "ON CONFLICT (team_id)" in sql
    assert "DO UPDATE SET" in sql
    assert "excluded.name" in sql


def test_upsert_preserves_nulls():

    repository, session = make_repository()

    repository.upsert(
        {
            "team_id": 1334,
            "name": "Bristol Rovers",
        },
        conflict_columns=("team_id",),
        preserve_nulls=True,
    )

    sql = compile_statement(session)

    assert "coalesce(" in sql.lower()


def test_primary_key_only_uses_do_nothing():

    repository, session = make_repository(
        SeasonRecord
    )

    repository.upsert(
        {"year": 2025},
        conflict_columns=("year",),
    )

    sql = compile_statement(session)

    assert "ON CONFLICT (year) DO NOTHING" in sql


def test_empty_batch():

    repository, session = make_repository()

    repository.upsert_many(
        [],
        conflict_columns=("team_id",),
    )

    session.execute.assert_not_called()


def test_duplicate_primary_keys():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="Duplicate primary key",
    ):

        repository.upsert_many(
            [
                {"team_id": 1334, "name": "Team A"},
                {"team_id": 1334, "name": "Team B"},
            ],
            conflict_columns=("team_id",),
        )

    session.execute.assert_not_called()


def test_unknown_columns():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="Unknown database columns",
    ):

        repository.upsert(
            {
                "team_id": 1334,
                "unknown": "value",
            },
            conflict_columns=("team_id",),
        )


def test_inconsistent_row_columns():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="same columns",
    ):

        repository.upsert_many(
            [
                {"team_id": 1334, "name": "Team A"},
                {"team_id": 1842},
            ],
            conflict_columns=("team_id",),
        )


def test_missing_primary_key():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="Missing primary key",
    ):

        repository.upsert(
            {"name": "Bristol Rovers"},
            conflict_columns=("team_id",),
        )


def test_null_primary_key():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="Null primary key",
    ):

        repository.upsert(
            {"team_id": None},
            conflict_columns=("team_id",),
        )


def test_invalid_conflict_columns():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="Conflict columns",
    ):

        repository.upsert(
            {
                "team_id": 1334,
                "name": "Bristol Rovers",
            },
            conflict_columns=("name",),
        )


def test_batch_size():

    repository, session = make_repository()

    rows = [
        {
            "team_id": index,
            "name": f"Team {index}",
        }
        for index in range(5)
    ]

    repository.upsert_many(
        rows,
        conflict_columns=("team_id",),
        batch_size=2,
    )

    assert session.execute.call_count == 3


def test_invalid_batch_size():

    repository, session = make_repository()

    with pytest.raises(
        ValueError,
        match="Batch size",
    ):

        repository.upsert_many(
            [{"team_id": 1334}],
            conflict_columns=("team_id",),
            batch_size=0,
        )


def test_repository_does_not_commit():

    repository, session = make_repository()

    repository.upsert(
        {
            "team_id": 1334,
            "name": "Bristol Rovers",
        },
        conflict_columns=("team_id",),
    )

    session.commit.assert_not_called()
    session.rollback.assert_not_called()

    session.flush.assert_called_once()
    session.expire_all.assert_called_once()