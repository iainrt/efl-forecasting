from collections.abc import Iterable, Mapping
from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from src.database.base import Base


RecordType = TypeVar(
    "RecordType",
    bound=Base,
)


class BaseRepository(Generic[RecordType]):
    """Common database operations for ORM records."""

    def __init__(
        self,
        session: Session,
        model: type[RecordType],
    ) -> None:

        self.session = session
        self.model = model

    def get(
        self,
        identity: Any,
    ) -> RecordType | None:
        """Retrieve a record by its primary key."""

        return self.session.get(
            self.model,
            identity,
        )

    def get_all(self) -> list[RecordType]:
        """Retrieve all records."""

        statement = select(self.model)

        return list(
            self.session.scalars(statement).all()
        )

    def count(self) -> int:
        """Count records in the table."""

        statement = (
            select(func.count())
            .select_from(self.model)
        )

        return self.session.execute(
            statement
        ).scalar_one()

    def exists(self, identity: Any) -> bool:
        """Check whether a primary key exists."""

        return self.get(identity) is not None

    def upsert(
        self,
        values: Mapping[str, Any],
        conflict_columns: Iterable[str],
        *,
        preserve_nulls: bool = False,
    ) -> None:
        """Insert or update a single record."""

        self.upsert_many(
            [values],
            conflict_columns,
            preserve_nulls=preserve_nulls,
        )

    def upsert_many(
        self,
        rows: Iterable[Mapping[str, Any]],
        conflict_columns: Iterable[str],
        *,
        preserve_nulls: bool = False,
        batch_size: int = 500,
    ) -> None:
        """Insert or update records in batches."""

        if batch_size < 1:
            raise ValueError(
                "Batch size must be positive"
            )

        rows = [dict(row) for row in rows]
        conflict_columns = tuple(conflict_columns)

        if not rows:
            return

        table = self.model.__table__

        primary_key = {
            column.name
            for column in table.primary_key.columns
        }

        if (
            not conflict_columns
            or set(conflict_columns) != primary_key
            or len(conflict_columns) != len(primary_key)
        ):
            raise ValueError(
                "Conflict columns must match the primary key"
            )

        expected_columns = set(rows[0])
        valid_columns = set(table.columns.keys())

        if not expected_columns <= valid_columns:
            raise ValueError("Unknown database columns")

        if not primary_key <= expected_columns:
            raise ValueError("Missing primary key columns")

        identities = set()

        for row in rows:

            if set(row) != expected_columns:
                raise ValueError(
                    "All rows must contain the same columns"
                )

            identity = tuple(
                row[column]
                for column in conflict_columns
            )

            if any(value is None for value in identity):
                raise ValueError("Null primary key value")

            if identity in identities:
                raise ValueError(
                    f"Duplicate primary key: {identity}"
                )

            identities.add(identity)

        # Flush pending ORM operations before executing
        # table-level SQL statements.
        self.session.flush()

        for start in range(0, len(rows), batch_size):

            batch = rows[start:start + batch_size]

            statement = insert(table).values(batch)

            update_values = {}

            for column in table.columns:

                name = column.name

                if name in conflict_columns:
                    continue

                if name not in expected_columns:
                    continue

                incoming = statement.excluded[name]

                if preserve_nulls:

                    update_values[name] = func.coalesce(
                        incoming,
                        table.c[name],
                    )

                else:

                    update_values[name] = incoming

            if update_values:

                statement = statement.on_conflict_do_update(
                    index_elements=list(conflict_columns),
                    set_=update_values,
                )

            else:

                statement = statement.on_conflict_do_nothing(
                    index_elements=list(conflict_columns),
                )

            self.session.execute(statement)

        # Core SQL bypasses normal ORM attribute tracking.
        # Expire cached objects so subsequent reads refresh them.
        self.session.expire_all()