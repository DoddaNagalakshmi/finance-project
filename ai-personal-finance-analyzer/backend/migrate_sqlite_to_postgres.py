import os

from dotenv import load_dotenv
from sqlalchemy import MetaData, create_engine, func, select, text
from sqlalchemy.engine import make_url

load_dotenv()

from config import normalize_database_url


def migrate_data():
    source_url = os.getenv("SOURCE_DATABASE_URL", "sqlite:///instance/finance.db")
    target_url = os.getenv("DATABASE_URL")
    if not target_url:
        raise RuntimeError("Set DATABASE_URL to the Neon PostgreSQL connection URL.")

    source_url = normalize_database_url(source_url)
    target_url = normalize_database_url(target_url)
    if make_url(source_url).get_backend_name() != "sqlite":
        raise RuntimeError("SOURCE_DATABASE_URL must point to the existing SQLite database.")
    if make_url(target_url).get_backend_name() != "postgresql":
        raise RuntimeError("DATABASE_URL must point to PostgreSQL.")

    source_engine = create_engine(source_url)
    target_engine = create_engine(target_url, pool_pre_ping=True)
    source_metadata = MetaData()
    target_metadata = MetaData()

    try:
        source_metadata.reflect(bind=source_engine)
        target_metadata.reflect(bind=target_engine)
        source_tables = set(source_metadata.tables)
        target_tables = set(target_metadata.tables)

        with source_engine.connect() as source_connection:
            unrecognized = []
            for name in sorted(source_tables - target_tables):
                if source_connection.execute(
                    select(func.count()).select_from(source_metadata.tables[name])
                ).scalar_one():
                    unrecognized.append(name)
            if unrecognized:
                raise RuntimeError(
                    "SQLite contains non-empty tables missing from PostgreSQL schema: "
                    + ", ".join(unrecognized)
                )

        table_counts = {}
        with target_engine.connect() as target_connection:
            for name in sorted(target_tables):
                table = target_metadata.tables[name]
                count = target_connection.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()
                if count:
                    raise RuntimeError(
                        f"PostgreSQL table {name!r} is not empty; refusing to risk duplicate or conflicting rows."
                    )

        with source_engine.connect() as source_connection, target_engine.begin() as target_connection:
            for target_table in target_metadata.sorted_tables:
                name = target_table.name
                if name not in source_tables:
                    continue
                source_table = source_metadata.tables[name]
                result = source_connection.execution_options(
                    stream_results=True
                ).execute(select(source_table))
                copied = 0
                while rows := result.fetchmany(1000):
                    mappings = [dict(row._mapping) for row in rows]
                    if name == "user":
                        for mapping in mappings:
                            mapping.setdefault("role", "user")
                            mapping.setdefault("account_status", "active")
                    target_connection.execute(
                        target_table.insert(),
                        mappings,
                    )
                    copied += len(rows)
                table_counts[name] = copied

            if target_engine.dialect.name == "postgresql":
                preparer = target_engine.dialect.identifier_preparer
                for name, count in table_counts.items():
                    table = target_metadata.tables[name]
                    id_column = table.columns.get("id")
                    if not count or id_column is None or not id_column.primary_key:
                        continue
                    quoted_table = preparer.quote(name)
                    quoted_id = preparer.quote("id")
                    target_connection.execute(text(
                        "SELECT setval(pg_get_serial_sequence(:table_name, 'id'), "
                        f"COALESCE(MAX({quoted_id}), 1), MAX({quoted_id}) IS NOT NULL) "
                        f"FROM {quoted_table}"
                    ), {"table_name": name})

        print("Copied rows from SQLite to PostgreSQL without modifying the SQLite source:")
        for name, count in sorted(table_counts.items()):
            print(f"  {name}: {count}")
    finally:
        source_engine.dispose()
        target_engine.dispose()


if __name__ == "__main__":
    migrate_data()
