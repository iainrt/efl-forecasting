from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable
from sqlalchemy import inspect

from src.database.base import Base
from src.database.mappers.team import (
    to_domain,
    to_record,
)
from src.database.models import TeamRecord
from src.models.team import Team
from src.storage.json_store import load_json


def main():

    print("Registered ORM tables:")
    print(list(Base.metadata.tables))

    print("\nTeam table columns:")

    for column in TeamRecord.__table__.columns:

        print(
            f"{column.name:<15}"
            f"{str(column.type):<15}"
            f"Nullable: {column.nullable!s:<6}"
            f"Primary key: {column.primary_key}"
        )

    print("\nGenerated PostgreSQL DDL:")

    statement = CreateTable(
        TeamRecord.__table__
    )

    print(
        statement.compile(
            dialect=postgresql.dialect()
        )
    )

    data = load_json("teams/42/2025.json")

    teams = [
        Team.from_json(record)
        for record in data["response"]
    ]

    records = [
        to_record(team)
        for team in teams
    ]

    restored_teams = [
        to_domain(record)
        for record in records
    ]

    print("\nDomain objects:", len(teams))
    print("ORM objects:", len(records))
    print("Restored objects:", len(restored_teams))

    print("\nExample ORM object:")
    print(repr(records[0]))

    print(
        "\nRound-trip mapping successful:",
        teams == restored_teams,
    )

    state = inspect(records[0])

    print("\nORM object state:")
    print("Transient:", state.transient)
    print("Pending:", state.pending)
    print("Persistent:", state.persistent)
    print("Detached:", state.detached)


if __name__ == "__main__":
    main()