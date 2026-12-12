import pytest

from sqlalchemy import CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from src.database.base import Base
from src.database.models import (
    LeagueRecord,
    LeagueSeasonRecord,
    MatchRecord,
    SeasonRecord,
    TeamMatchStatsRecord,
    TeamRecord,
    TeamSeasonRecord,
)


EXPECTED_TABLES = {
    "teams",
    "leagues",
    "seasons",
    "league_seasons",
    "team_seasons",
    "matches",
    "team_match_stats",
}


def test_all_tables_registered():

    assert set(Base.metadata.tables) == EXPECTED_TABLES


@pytest.mark.parametrize(
    "model, expected",
    [
        (TeamRecord, ["team_id"]),
        (LeagueRecord, ["league_id"]),
        (SeasonRecord, ["year"]),
        (
            LeagueSeasonRecord,
            ["league_id", "season"],
        ),
        (
            TeamSeasonRecord,
            ["team_id", "league_id", "season"],
        ),
        (MatchRecord, ["match_id"]),
        (
            TeamMatchStatsRecord,
            ["match_id", "team_id"],
        ),
    ],
)
def test_primary_keys(model, expected):

    assert list(
        model.__table__.primary_key.columns.keys()
    ) == expected


def foreign_key_targets(model):

    return {
        foreign_key.target_fullname
        for foreign_key in model.__table__.foreign_keys
    }


def test_league_season_foreign_keys():

    assert foreign_key_targets(
        LeagueSeasonRecord
    ) == {
        "leagues.league_id",
        "seasons.year",
    }


def test_team_season_foreign_keys():

    assert foreign_key_targets(
        TeamSeasonRecord
    ) == {
        "teams.team_id",
        "league_seasons.league_id",
        "league_seasons.season",
    }


def test_match_foreign_keys():

    assert foreign_key_targets(
        MatchRecord
    ) == {
        "teams.team_id",
        "league_seasons.league_id",
        "league_seasons.season",
    }


def test_team_match_stats_foreign_keys():

    assert foreign_key_targets(
        TeamMatchStatsRecord
    ) == {
        "matches.match_id",
        "teams.team_id",
    }


@pytest.mark.parametrize(
    "model",
    [
        TeamSeasonRecord,
        MatchRecord,
    ],
)
def test_composite_league_season_foreign_key(model):

    constraints = (
        model.__table__.foreign_key_constraints
    )

    assert any(
        tuple(
            element.parent.name
            for element in constraint.elements
        ) == ("league_id", "season")
        and tuple(
            element.target_fullname
            for element in constraint.elements
        ) == (
            "league_seasons.league_id",
            "league_seasons.season",
        )
        for constraint in constraints
    )


def test_league_season_coverage_jsonb():

    column = LeagueSeasonRecord.__table__.c.coverage

    assert isinstance(column.type, JSONB)
    assert column.nullable is False


def test_match_timezone_aware():

    column = MatchRecord.__table__.c.kickoff

    assert column.type.timezone is True


def test_match_scores_nullable():

    from src.database.models.match import SCORE_COLUMNS

    for name in SCORE_COLUMNS:

        assert MatchRecord.__table__.c[name].nullable


def test_all_team_statistics_nullable():

    columns = [
        column
        for column in TeamMatchStatsRecord.__table__.columns
        if column.name not in {"match_id", "team_id"}
    ]

    assert len(columns) == 18

    assert all(
        column.nullable
        for column in columns
    )


def test_match_constraints():

    constraints = {
        constraint.name
        for constraint in MatchRecord.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert "ck_matches_different_teams" in constraints
    assert len(constraints) == 11


def test_team_match_stats_constraints():

    constraints = {
        constraint.name
        for constraint in (
            TeamMatchStatsRecord.__table__.constraints
        )
        if isinstance(constraint, CheckConstraint)
    }

    assert len(constraints) == 18

    assert (
        "ck_team_match_stats_xg_nonnegative"
        in constraints
    )

    assert (
        "ck_team_match_stats_accurate_passes"
        in constraints
    )


def test_goals_prevented_has_no_sign_constraint():

    constraints = [
        constraint
        for constraint in (
            TeamMatchStatsRecord.__table__.constraints
        )
        if isinstance(constraint, CheckConstraint)
    ]

    assert all(
        "goals_prevented" not in str(constraint.sqltext)
        for constraint in constraints
    )


def test_table_dependency_order():

    tables = [
        table.name
        for table in Base.metadata.sorted_tables
    ]

    assert tables.index("leagues") < tables.index(
        "league_seasons"
    )

    assert tables.index("seasons") < tables.index(
        "league_seasons"
    )

    assert tables.index("league_seasons") < tables.index(
        "matches"
    )

    assert tables.index("matches") < tables.index(
        "team_match_stats"
    )


@pytest.mark.parametrize(
    "table_name",
    sorted(EXPECTED_TABLES),
)
def test_postgresql_ddl_compiles(table_name):

    table = Base.metadata.tables[table_name]

    ddl = str(
        CreateTable(table).compile(
            dialect=postgresql.dialect()
        )
    )

    assert f"CREATE TABLE {table_name}" in ddl


def test_match_indexes():

    indexes = {
        index.name
        for index in MatchRecord.__table__.indexes
    }

    assert indexes == {
        "ix_matches_league_season_kickoff",
        "ix_matches_home_team_kickoff",
        "ix_matches_away_team_kickoff",
    }