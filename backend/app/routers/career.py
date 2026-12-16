"""Additive private career APIs. Ownership is always supplied by the session."""
import asyncio
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, Response
from pydantic import Field
from psycopg.types.json import Jsonb

from app.accounts import User, public_account, rate_limit, request_ranking
from app.config import get_settings
from app.contracts import StrictModel
from app.cv import invalidate_private, metadata, process_upload
from app.db import get_conn

router = APIRouter(prefix="/api", tags=["career"])


class CareerPreferencesIn(StrictModel):
    context_version: int = Field(ge=1)
    career_preferences: str = Field(max_length=6000)


@router.post("/me/career-preferences")
def career_preferences(body: CareerPreferencesIn, user: User):
    with get_conn() as conn:
        updated = conn.execute("""update users set preferences=preferences||%s,context_version=context_version+1
            where id=%s and context_version=%s returning *""",
            (Jsonb({"career_preferences": body.career_preferences}), user["id"], body.context_version)).fetchone()
        if not updated:
            raise HTTPException(409, {"code": "context_version_conflict"})
        request_ranking(conn, user["id"], updated["context_version"])
    return public_account(updated)


@router.get("/me/cv")
def cv_status(user: User, response: Response):
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        row = conn.execute("select * from cv_documents where user_id=%s", (user["id"],)).fetchone()
    return metadata(row)


@router.post("/me/cv", openapi_extra={"requestBody":{"required":True,"content":{
    "application/pdf":{"schema":{"type":"string","format":"binary"}},
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document":{"schema":{"type":"string","format":"binary"}}}}})
async def upload_cv(request: Request, user: User, response: Response):
    response.headers["Cache-Control"] = "no-store"
    await asyncio.to_thread(rate_limit, request, "cv-upload", limit=5)
    maximum = get_settings().cv_max_bytes
    length = request.headers.get("content-length", "")
    if length.isdigit() and int(length) > maximum:
        raise HTTPException(413, {"code": "cv_size_limit", "max_bytes": maximum})
    content = bytearray()
    try:
        async with asyncio.timeout(20):
            async for chunk in request.stream():
                content.extend(chunk)
                if len(content) > maximum:
                    raise HTTPException(413, {"code": "cv_size_limit", "max_bytes": maximum})
    except TimeoutError:
        raise HTTPException(408, {"code": "cv_upload_timeout"}) from None
    return await asyncio.to_thread(process_upload, user["id"], bytes(content), request.headers.get("content-type", "").split(";")[0].strip())


@router.delete("/me/cv")
def delete_cv(user: User):
    with get_conn() as conn:
        conn.execute("select id from users where id=%s for update", (user["id"],))
        conn.execute("delete from cv_documents where user_id=%s", (user["id"],))
        invalidate_private(conn, user["id"])
        updated = conn.execute("update users set context_version=context_version+1 where id=%s returning context_version", (user["id"],)).fetchone()
        request_ranking(conn, user["id"], updated["context_version"])
    return {"status": "absent", **updated}


@router.post("/me/searches")
def search(user: User, request: Request, response: Response):
    from app.recommendations import search_catalog
    response.headers["Cache-Control"] = "no-store"
    rate_limit(request, "manual-search", limit=30)
    if not user["onboarding_complete"]:
        raise HTTPException(409, {"code": "profile_required"})
    return search_catalog(user["id"], manual=True)


@router.get("/me/searches/{search_id}")
def search_status(search_id: UUID, user: User, response: Response):
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        row = conn.execute("select * from search_runs where id=%s and user_id=%s", (search_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, {"code": "search_not_found"})
    return row


@router.get("/me/recommendations")
def recommendations(user: User, response: Response, page: int = Query(default=1, ge=1, le=10000)):
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        rows = conn.execute("""select r.*,o.canonical_url as url,o.status,o.data from recommendation_results r
            join opportunities o on o.id=r.opportunity_id where r.user_id=%s and r.context_version=%s and r.revision=o.revision
            and o.status='published' and (o.deadline is null or o.deadline >= (clock_timestamp() at time zone 'Asia/Tbilisi')::date)
            and not exists(select 1 from user_opportunities u where u.user_id=r.user_id and u.opportunity_id=o.id and u.dismissed)
            and r.result->>'classification' in ('strong','potential')
            order by (r.result->>'score')::int desc,r.opportunity_id limit 31 offset %s""", (user["id"], user["context_version"], (page-1)*30)).fetchall()
    return {"items": rows[:30], "has_more": len(rows)>30, "context_version": user["context_version"]}


@router.get("/me/feedback")
def feedback_history(user: User, response: Response, page: int = Query(default=1, ge=1, le=10000)):
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        rows = conn.execute("""select id,opportunity_id,action,reason,notes,vacancy_context,occurred_at,context_version
            from feedback_events where user_id=%s order by occurred_at desc,id limit 31 offset %s""", (user["id"],(page-1)*30)).fetchall()
    return {"items":rows[:30],"has_more":len(rows)>30}


@router.get("/me/recommendation-history")
def recommendation_history(user: User, response: Response, page: int = Query(default=1, ge=1, le=10000)):
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        rows = conn.execute("""select r.*,o.canonical_url as url,o.status as current_vacancy_status from recommendation_results r
            join opportunities o on o.id=r.opportunity_id where r.user_id=%s
            order by r.evaluated_at desc,r.opportunity_id,r.context_version limit 31 offset %s""", (user["id"],(page-1)*30)).fetchall()
    return {"items":rows[:30],"has_more":len(rows)>30}


@router.get("/opportunities/{opportunity_id}/summary")
def summary(opportunity_id: UUID, response: Response, language: Literal["ka", "en"] = "ka"):
    from app.summaries import get_summary
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        row = conn.execute("select * from opportunities where id=%s and status in ('published','expired')", (opportunity_id,)).fetchone()
        if not row:
            raise HTTPException(404, {"code": "opportunity_not_found"})
        return get_summary(conn, row, language)
