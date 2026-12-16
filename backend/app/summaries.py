"""Language/revision-cached general summaries; never confuses them with fit."""
from psycopg.types.json import Jsonb

from app.ai import DeferredAI, generate
from app.contracts import Opportunity, VacancySummary
from app.db import get_conn


def source_projection(row):
    return Opportunity(**row["data"]).model_dump(mode="json")


def get_summary(conn, row, language):
    key = (row["id"], row["revision"], language)
    cached = conn.execute("select * from vacancy_summaries where opportunity_id=%s and revision=%s and language=%s", key).fetchone()
    if not cached:
        conn.execute("insert into vacancy_summaries(opportunity_id,revision,language,status) values (%s,%s,%s,'pending') on conflict do nothing", key)
        conn.execute("insert into jobs(kind,dedupe_key,payload) values ('summary',%s,%s) on conflict do nothing",
            (f"summary:{row['id']}:{row['revision']}:{language}", Jsonb({"opportunity_id": str(row["id"]), "revision": row["revision"], "language": language})))
    return {"status": cached["status"] if cached else "pending", "summary": cached["result"] if cached else None,
        "error_category": cached["error_category"] if cached else None, "language": language, "revision": row["revision"],
        "source_url": row["canonical_url"], "original": source_projection(row), "personalized": False}


def summarize_job(job):
    payload = job["payload"]
    key = (payload["opportunity_id"], payload["revision"], payload["language"])
    with get_conn() as conn:
        row = conn.execute("select * from opportunities where id=%s and revision=%s and status in ('published','expired')", key[:2]).fetchone()
        if not row:
            return {"status": "superseded"}
    try:
        result = generate("summary", {"opportunity_id": str(row["id"]), "opportunity": source_projection(row), "language": payload["language"]},
            VacancySummary, f"summary:{row['id']}:{row['revision']}:{payload['language']}", job_id=job["id"], opportunity_id=row["id"])
    except DeferredAI as error:
        with get_conn() as conn:
            conn.execute("""update vacancy_summaries set status=%s,error_category=%s,updated_at=clock_timestamp()
                where opportunity_id=%s and revision=%s and language=%s""",
                ("failed" if job["attempts"] >= 3 and error.category in ("invalid_output", "provider_error") else "deferred", error.category, *key))
        raise
    with get_conn() as conn:
        conn.execute("""update vacancy_summaries set status='ready',result=%s,error_category=null,updated_at=clock_timestamp()
            where opportunity_id=%s and revision=%s and language=%s""", (Jsonb(result.model_dump(mode="json")), *key))
    return {"status": "ready"}
