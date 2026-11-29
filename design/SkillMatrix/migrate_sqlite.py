"""Copy an existing SkillMatrix SQLite database into an empty PostgreSQL database."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import psycopg
from psycopg import sql

from skillmatrix_db import DB_PATH, db_session, init_db

# Parent tables precede the tables that reference them.
TABLES = (
    "departments", "cells", "stations", "employees", "users", "skills",
    "employee_skills", "station_requirements", "assignments", "performance_logs",
    "training_plans", "audit_log",
)


def migrate(source_path: Path) -> dict[str, int]:
    source_uri = source_path.resolve().as_uri() + "?mode=ro"
    counts = {}
    with closing(sqlite3.connect(source_uri, uri=True)) as source:
        source.row_factory = sqlite3.Row
        source.execute("BEGIN")
        sequences = dict(source.execute("SELECT name, seq FROM sqlite_sequence"))
        init_db()
        with db_session() as target:
            target.execute(sql.SQL("LOCK TABLE {} IN SHARE ROW EXCLUSIVE MODE").format(
                sql.SQL(", ").join(map(sql.Identifier, TABLES)),
            ))
            for table in TABLES:
                table_name = sql.Identifier(table)
                if target.execute(sql.SQL("SELECT 1 FROM {} LIMIT 1").format(table_name)).fetchone():
                    raise ValueError(f"Tabela PostgreSQL {table} contine deja date.")

                rows = source.execute(f"SELECT * FROM {table}")
                columns = [column[0] for column in rows.description]
                insert = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                    table_name,
                    sql.SQL(", ").join(map(sql.Identifier, columns)),
                    sql.SQL(", ").join(sql.Placeholder() for _ in columns),
                )
                count = 0
                highest_id = sequences.get(table, 0)
                for row in rows:
                    target.execute(insert, tuple(row))
                    highest_id = max(highest_id, row["id"])
                    count += 1
                target.execute(sql.SQL("ALTER TABLE {} ALTER COLUMN id RESTART WITH {}").format(
                    table_name, sql.Literal(highest_id + 1),
                ))
                counts[table] = count
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=DB_PATH)
    args = parser.parse_args()
    try:
        counts = migrate(args.source)
    except (sqlite3.Error, psycopg.Error, ValueError) as error:
        parser.exit(1, f"Migrarea a esuat: {error}\n")
    print(f"Migrare finalizata: {sum(counts.values())} randuri.")
    for table, count in counts.items():
        print(f"  {table}: {count}")


if __name__ == "__main__":
    main()
