"""Inspect by default; apply additive migrations only to an explicitly named DB.

python -m scripts.migrate
python -m scripts.migrate --apply --expect-database careercards_test_dev
Never runs schema.sql on a nonempty schema. Never resets application data.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from app.db import get_conn

ROOT = Path(__file__).resolve().parents[1] / "sql"


def inspect(conn):
    target = conn.execute("select current_database() as database, current_schema() as schema, current_user as role").fetchone()
    tables = conn.execute("select table_name from information_schema.tables where table_schema=current_schema() and table_type='BASE TABLE'").fetchall()
    columns = conn.execute("select table_name,column_name from information_schema.columns where table_schema=current_schema()").fetchall()
    constraints = conn.execute("select conname,pg_get_constraintdef(c.oid) as definition from pg_constraint c join pg_namespace n on n.oid=c.connamespace where n.nspname=current_schema()").fetchall()
    history = conn.execute("select version,checksum from schema_migrations order by version").fetchall() if any(t["table_name"] == "schema_migrations" for t in tables) else []
    return {**target, "tables": sorted(t["table_name"] for t in tables), "columns": columns,
            "constraints": constraints, "history": history}


def apply(conn, expected_database):
    conn.execute("select pg_advisory_lock(hashtextextended('careercards:migrate',0))")
    try:
        state = inspect(conn)
        if state["database"] != expected_database:
            raise RuntimeError("Target database name does not match --expect-database")
        if not state["tables"]:
            with conn.transaction():
                conn.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))
        elif "cards" not in state["tables"]:
            raise RuntimeError("Unrecognized nonempty schema; review target manually")
        conn.execute("""create table if not exists schema_migrations (
                     version text primary key, checksum text not null,
                     applied_at timestamptz not null default clock_timestamp(), baseline boolean not null default false)""")
        for path in sorted((ROOT / "migrations").glob("*.sql")):
            version = path.name.split("_", 1)[0]
            sql = path.read_text(encoding="utf-8")
            checksum = hashlib.sha256(sql.encode()).hexdigest()
            state = inspect(conn)
            history = {r["version"]: r["checksum"] for r in state["history"]}
            if version in history:
                if history[version] != checksum:
                    raise RuntimeError(f"Migration {version} checksum changed; review before continuing")
                continue
            columns = {(r["table_name"], r["column_name"]) for r in state["columns"]}
            constraints = {r["conname"]: r["definition"] for r in state["constraints"]}
            present = {
                "001": ("decisions", "ms_total") in columns and "decisions_card_set_fkey" in constraints and "cards_set_id_id_key" in constraints,
                "002": "student_set_sessions" in state["tables"] and ("card_set_completions", "qualifies") in columns,
                "003": ("analytics_outbox", "next_attempt_at") in columns,
                "004": "student_starts_card_set" in constraints.get("analytics_outbox_event_check", ""),
            }.get(version, False)
            with conn.transaction():
                if not present:
                    # Historical files own BEGIN/COMMIT. Remove only standalone
                    # transaction delimiters so DDL + history commit atomically.
                    body = re.sub(r"(?im)^\s*(begin|commit);\s*$", "", sql)
                    conn.execute(body)
                conn.execute("insert into schema_migrations(version,checksum,baseline) values (%s,%s,%s)",
                             (version, checksum, present))
        return inspect(conn)
    finally:
        conn.execute("select pg_advisory_unlock(hashtextextended('careercards:migrate',0))")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--expect-database")
    args = parser.parse_args()
    if args.apply and not args.expect_database:
        parser.error("--apply requires --expect-database with the verified database name")
    try:
        with get_conn() as conn:
            conn.autocommit = True
            result = apply(conn, args.expect_database) if args.apply else inspect(conn)
        print(json.dumps(result, default=str, indent=2))
    except Exception as error:
        # psycopg exception strings can contain connection details. Never echo them.
        print(json.dumps({"ok": False, "error_category": type(error).__name__, "action": "Check target/configuration and migration compatibility; no reset was performed"}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
