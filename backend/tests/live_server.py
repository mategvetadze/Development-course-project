"""Disposable HTTP integration fixture. TEST_DATABASE_URL safety checks are shared
with the API tests. Run from backend: python tests/live_server.py
Then opt into app/tests/integration.test.mjs. No live analytics are configured.
"""
import os
import sys
from pathlib import Path
from uuid import uuid4

import psycopg
import uvicorn
from cryptography.fernet import Fernet
from psycopg.conninfo import make_conninfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["CORS_ORIGINS"] = "http://127.0.0.1:55441"
os.environ["TOKEN_ENCRYPTION_KEY"] = Fernet.generate_key().decode()
from test_api import BASE_URL, ROOT, app, get_conn, get_settings
from app.accounts import User
from app.connectors import Listing
from app.contracts import Opportunity
from app.notifications import select_matches
from app.sources import ingest, seed_registry


@app.post("/test/opportunity")
def workspace_fixture():
    """Synthetic source facts exist only in the guarded disposable HTTP fixture."""
    key = str(uuid4())
    data = Opportunity(category="internship", title="Synthetic law internship", field="Law", city="ქუთაისი",
                       student_eligibility="eligible", languages=["English"], schedule="Part-time",
                       deadline="2027-12-31", deadline_raw="2027-12-31", deadline_precision="day")
    with get_conn() as conn:
        seed_registry(conn)
        source = conn.execute("select * from sources where id='hr-ge'").fetchone()
        identifier, _ = ingest(conn, source, Listing(key, "https://www.hr.ge/announcement/" + key,
                              "Synthetic opportunity evidence for the disposable browser test.", data, structured=True))
    return {"id": str(identifier)}


@app.post("/test/notifications/run")
def workspace_notification_pass(user: User):
    # Executes the real matching handler with no external transport or collection.
    return select_matches(user["id"])


@app.get("/test/state/{anonymous_id}")
def test_state(anonymous_id: str):
    # Test-fixture-only route; app.main does not expose it in deployment.
    with get_conn() as conn:
        decisions = conn.execute("select count(*) as n from decisions where anonymous_id=%s", (anonymous_id,)).fetchone()["n"]
        completions = conn.execute("select id::text, ms_total, qualifies, environment from card_set_completions where anonymous_id=%s",
                                   (anonymous_id,)).fetchall()
        events = conn.execute("select event, properties from analytics_outbox where distinct_id=%s", (anonymous_id,)).fetchall()
    return {"decisions": decisions, "completions": completions, "events": events}


if __name__ == "__main__":
    schema = "live_test_" + uuid4().hex
    with psycopg.connect(BASE_URL, autocommit=True) as conn:
        conn.execute(f'create schema "{schema}"')
    os.environ["DATABASE_URL"] = make_conninfo(BASE_URL, options=f"-c search_path={schema}")
    get_settings.cache_clear()
    try:
        with get_conn() as conn:
            conn.execute((ROOT / "sql/schema.sql").read_text())
            conn.execute((ROOT / "sql/migrations/005_opportunity_platform.sql").read_text(encoding="utf-8"))
            conn.execute((ROOT / "sql/migrations/006_delivery_and_job_guards.sql").read_text(encoding="utf-8"))
            conn.execute((ROOT / "sql/migrations/007_notification_delivery_and_locale.sql").read_text(encoding="utf-8"))
            conn.execute((ROOT / "sql/migrations/008_career_context_and_recommendations.sql").read_text(encoding="utf-8"))
        uvicorn.run(app, host="127.0.0.1", port=55440, log_level="warning")
    finally:
        with psycopg.connect(BASE_URL, autocommit=True) as conn:
            conn.execute(f'drop schema "{schema}" cascade')
