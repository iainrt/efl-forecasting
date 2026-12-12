from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable

from src.database.base import Base
import src.database.models


def main():

    tables = Base.metadata.sorted_tables

    print("Registered tables:", len(tables))

    print("\nTable dependency order:")

    for number, table in enumerate(tables, start=1):

        print(
            f"{number}. {table.name} "
            f"({len(table.columns)} columns)"
        )

    dialect = postgresql.dialect()

    for table in tables:

        print("\n" + "=" * 70)
        print(f"TABLE: {table.name}")
        print("=" * 70)

        print("\nPrimary key:")
        print(list(table.primary_key.columns.keys()))

        print("\nForeign keys:")

        for constraint in table.foreign_key_constraints:

            local_columns = [
                element.parent.name
                for element in constraint.elements
            ]

            target_columns = [
                element.target_fullname
                for element in constraint.elements
            ]

            print(
                f"  {local_columns} "
                f"-> {target_columns}"
            )

        print("\nGenerated DDL:")

        print(
            CreateTable(table).compile(
                dialect=dialect
            )
        )

        print("\nIndexes:")

        for index in sorted(
            table.indexes,
            key=lambda item: item.name,
        ):

            print(
                CreateIndex(index).compile(
                    dialect=dialect
                )
            )

    print("\nSchema inspection complete.")
    print("No database changes were made.")


if __name__ == "__main__":
    main()