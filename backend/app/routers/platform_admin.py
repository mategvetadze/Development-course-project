"""Curator source, draft and job operations; no student sees internal diagnostics."""
import hashlib
import secrets
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from psycopg.types.json import Jsonb
from pydantic import Field

from app.auth import require_admin
from app.contracts import Category, Opportunity, StrictModel, legacy_card
from app.connectors import Listing, clean_text
from app.db import get_conn
from app.jobs import enqueue
from app.safe_fetch import public_url
from app.sources import ingest, seed_registry

router = APIRouter(prefix="/api/admin/platform", tags=["platform admin"], dependencies=[Depends(require_admin)])


class SourceIn(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9-]{3,60}$")
    name: str = Field(min_length=2, max_length=120)
    url: str = Field(max_length=2000)
    official_url: str = Field(max_length=2000)
    connector: Literal["jobs", "hr", "tbc", "bog", "wordpress", "provider", "manual"]
    categories: list[Category] = Field(min_length=1, max_length=4)
    allowed_hosts: list[str] = Field(min_length=1, max_length=10)
    enabled: bool = False
    interval_seconds: int = Field(default=7200, ge=3600, le=604800)


class SourceState(StrictModel):
    enabled: bool
    interval_seconds: int = Field(default=7200, ge=3600, le=604800)


class ReviewIn(StrictModel):
    data: Opportunity
    revision: int = Field(ge=1)
    action: Literal["approve", "draft", "reject"]
    evidence_checked: bool = False


class ImportIn(StrictModel):
    source_id: str = Field(max_length=100)
    url: str = Field(max_length=2000)
    text: str = Field(min_length=30, max_length=20000)
    category: Category = "job"
    title: str = Field(min_length=2, max_length=300)


@router.get("/overview")
def overview():
    with get_conn() as conn:
        seed_registry(conn)
        sources = conn.execute("select * from sources order by name,id").fetchall()
        jobs = conn.execute("""select id,kind,state,attempts,last_error,run_after,lease_until,created_at,checkpoint
             from jobs order by created_at desc limit 50""").fetchall()
        heartbeat = conn.execute("select * from worker_heartbeats").fetchall()
        email = conn.execute("select state,count(*) as count from email_outbox group by state").fetchall()
        drafts = conn.execute("select count(*) as count from opportunities where status in ('draft','review')").fetchone()["count"]
        ai = conn.execute("select * from ai_usage where day=current_date").fetchone()
    return {"sources": sources, "jobs": jobs, "worker": heartbeat, "email_outbox": email, "drafts": drafts, "ai_usage": ai}


@router.post("/sources")
def add_source(body: SourceIn):
    url = public_url(body.url, body.allowed_hosts)
    official_url = public_url(body.official_url)
    if any(not host or "/" in host or ":" in host for host in body.allowed_hosts):
        raise HTTPException(422, "Use exact public hostnames")
    with get_conn() as conn:
        conn.execute("""insert into sources(id,name,url,official_url,connector,categories,allowed_hosts,enabled,interval_seconds)
            values (%s,%s,%s,%s,%s,%s,%s,%s,%s)""", (body.id, body.name, url, official_url, body.connector,
            Jsonb(body.categories), Jsonb(body.allowed_hosts), body.enabled, body.interval_seconds))
        conn.execute("insert into admin_audit(action,object_id) values ('source_added',%s)", (body.id,))
    return {"ok": True}


@router.post("/sources/{source_id}")
def change_source(source_id: str, body: SourceState):
    with get_conn() as conn:
        row = conn.execute("""update sources set enabled=%s,interval_seconds=%s,use_default_interval=false,status=case when %s then 'unchecked' else 'disabled' end
            where id=%s returning id""", (body.enabled, body.interval_seconds, body.enabled, source_id)).fetchone()
        if not row:
            raise HTTPException(404, "Source not found")
        conn.execute("insert into admin_audit(action,object_id) values ('source_changed',%s)", (source_id,))
    return {"ok": True}


@router.post("/sources/{source_id}/scan")
def scan_source(source_id: str):
    with get_conn() as conn:
        source = conn.execute("select * from sources where id=%s", (source_id,)).fetchone()
        if not source or not source["enabled"] or source["connector"] == "manual":
            raise HTTPException(409, "Enable a compatible connector first")
        existing = conn.execute("select id from jobs where kind='collect' and payload->>'source_id'=%s and state in ('pending','running','deferred')", (source_id,)).fetchone()
        row = existing or enqueue(conn, "collect", "manual-scan:" + source_id + ":" + secrets.token_hex(8), {"source_id": source_id})
    return {"queued": True, "job_id": row["id"]}


@router.get("/drafts")
def drafts(page: int = Query(default=1, ge=1), status: Literal["review", "published", "expired", "rejected"] = "review"):
    with get_conn() as conn:
        rows = conn.execute("select * from opportunities where status=%s order by updated_at desc,id limit 21 offset %s", (status, (page - 1) * 20)).fetchall()
    return {"items": rows[:20], "has_more": len(rows) > 20}


@router.get("/drafts/{opportunity_id}")
def inspect_draft(opportunity_id: UUID):
    with get_conn() as conn:
        row = conn.execute("select * from opportunities where id=%s", (opportunity_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Draft not found")
        evidence = conn.execute("select * from opportunity_evidence where opportunity_id=%s", (opportunity_id,)).fetchall()
    return {"opportunity": row, "evidence": evidence}


@router.post("/drafts/{opportunity_id}")
def review_draft(opportunity_id: UUID, body: ReviewIn):
    if body.action == "approve" and not body.evidence_checked:
        raise HTTPException(409, "Confirm original evidence and registration/eligibility/deadline uncertainty before approval")
    status = {"approve": "published", "draft": "review", "reject": "rejected"}[body.action]
    data = body.data.model_dump(mode="json")
    with get_conn() as conn:
        row = conn.execute("""update opportunities set data=%s,category=%s,deadline=%s,published_date=%s,status=%s,authority='curator',
            approved_at=case when %s='published' then clock_timestamp() else approved_at end,revision=revision+1,updated_at=clock_timestamp()
            where id=%s and revision=%s returning id""", (Jsonb(data), body.data.category, body.data.deadline, body.data.published_date,
            status, status, opportunity_id, body.revision)).fetchone()
        if not row:
            raise HTTPException(409, "Draft changed; reload the current revision")
        conn.execute("insert into admin_audit(action,object_id) values (%s,%s)", ("draft_" + body.action, str(opportunity_id)))
    return {"ok": True, "status": status}


@router.get("/drafts/{opportunity_id}/legacy-card")
def compatible_card(opportunity_id: UUID):
    with get_conn() as conn:
        row = conn.execute("select * from opportunities where id=%s and authority='curator' and status='published'", (opportunity_id,)).fetchone()
        if not row:
            raise HTTPException(409, "Approve and verify the draft first")
        try:
            result = legacy_card(Opportunity(**row["data"]))
        except ValueError as error:
            raise HTTPException(409, str(error)) from None
        evidence = conn.execute("select source_id from opportunity_evidence where opportunity_id=%s limit 1", (opportunity_id,)).fetchone()
    return {**result, "source_url": row["canonical_url"], "source": evidence["source_id"] if evidence else "Curator"}


@router.post("/import")
def import_text(body: ImportIn):
    with get_conn() as conn:
        source = conn.execute("select * from sources where id=%s", (body.source_id,)).fetchone()
        if not source:
            raise HTTPException(404, "Source not found")
        url = public_url(body.url, source["allowed_hosts"])
        text = clean_text(body.text)
        data = Opportunity(category=body.category, title=body.title, description=text[:12000], review_flags=["user_supplied_text_requires_review"])
        opportunity_id, changed = ingest(conn, source, Listing(hashlib.sha256(url.encode()).hexdigest(), url, text, data))
    return {"id": opportunity_id, "status": "review", "changed": changed}


@router.post("/jobs/{job_id}/retry")
def retry_job(job_id: UUID):
    with get_conn() as conn:
        row = conn.execute("""update jobs set state='pending',attempts=0,run_after=clock_timestamp(),last_error=null
              where id=%s and state in ('failed','deferred') returning id""", (job_id,)).fetchone()
        if not row:
            raise HTTPException(409, "Only failed/deferred jobs can be retried")
    return {"queued": True}
