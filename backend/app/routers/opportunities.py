"""Public grounded feed, with session-owned state and separate feed feedback."""
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response

from app.accounts import OptionalUser, User, context
from app.config import get_settings
from app.contracts import Category, FeedbackIn, Opportunity, RankingExplanation
from app.db import get_conn
from app.matching import CITY_GROUPS, city_key, feedback, rank

router = APIRouter(prefix="/api", tags=["opportunities"])


def serialize(conn, row, snapshot=None, user_id=None, explore=False):
    data = Opportunity(**row["data"])
    state = conn.execute("select saved,dismissed,opened_at from user_opportunities where user_id=%s and opportunity_id=%s", (user_id, row["id"])).fetchone() if user_id else None
    sources = conn.execute("""select e.source_id,s.name,e.url,e.last_seen_at,e.availability,e.availability_checked_at,s.status as source_status,
              s.last_success_at from opportunity_evidence e join sources s on s.id=e.source_id
              where e.opportunity_id=%s order by (s.connector in ('bog','tbc','wordpress','provider')) desc,e.first_seen_at""", (row["id"],)).fetchall()
    match = rank(data, snapshot, explore=explore)
    if snapshot and not explore:
        from app.recommendations import evaluated_match
        match = evaluated_match(conn,row,snapshot)
    if snapshot and snapshot.preferences.ai_personalization:
        key = f"rank:{user_id}:{snapshot.context_version}:{row['id']}:{row['revision']}:%"
        cached = conn.execute("select result from ai_cache where role='ranking' and cache_key like %s order by created_at desc limit 1", (key,)).fetchone()
        if cached:
            explanation = RankingExplanation.model_validate(cached["result"])
            match["reasons"] = list(dict.fromkeys(match["reasons"] + explanation.reasons))[:4]
            match["caveats"] = list(dict.fromkeys(match["caveats"] + explanation.caveats))[:4]
            match["explanation_source"] = "gemini"
    return {"id": str(row["id"]), "url": row["canonical_url"], "status": row["status"], "authority": row["authority"],
            "first_seen_at": row["first_seen_at"], "last_seen_at": row["last_seen_at"], "revision": row["revision"],
            "data": data.model_dump(mode="json"), "match": match,
            "state": state or {"saved": False, "dismissed": False, "opened_at": None}, "sources": sources}


@router.get("/opportunities")
def feed(response: Response, user: OptionalUser, q: str = Query(default="", max_length=120), category: Category | None = None,
         city: str = Query(default="", max_length=120), workplace: Literal["remote", "hybrid", "onsite"] | None = None,
         sort: Literal["recommended", "newest", "deadline"] = "recommended", page: int = Query(default=1, ge=1, le=10000),
         page_size: int = Query(default=12, ge=1, le=30), saved: bool = False, history: bool = False, explore: bool = False,
         group: Literal["employment", "learning"] | None = None, personalized: bool = False):
    response.headers["Cache-Control"] = "no-store"
    if (saved or history) and not user:
        raise HTTPException(401, "შენახულებისა და ისტორიის სანახავად შედით ანგარიშში")
    if personalized and not user:
        raise HTTPException(401, "პირადი შესაბამისობების სანახავად შედით ანგარიშში")
    if personalized and not user["onboarding_complete"]:
        raise HTTPException(409, "ჯერ შეინახეთ პროფილი და სასურველი პირობები")
    clauses = ["o.status='published'", "(o.deadline is null or o.deadline >= (clock_timestamp() at time zone 'Asia/Tbilisi')::date)"]
    args = []
    if saved or history:
        clauses[0] = "o.status in ('published','expired')"
        clauses.pop()
        clauses.append("exists (select 1 from user_opportunities u where u.opportunity_id=o.id and u.user_id=%s" + (" and u.saved" if saved else "") + ")")
        args.append(user["id"])
    elif user:
        clauses.append("not exists (select 1 from user_opportunities u where u.opportunity_id=o.id and u.user_id=%s and u.dismissed)")
        args.append(user["id"])
    if q:
        clauses.append("(o.data->>'title' ilike %s or o.data->>'organization' ilike %s or o.data->>'field' ilike %s)")
        args.extend([f"%{q}%"] * 3)
    if category:
        clauses.append("o.category=%s")
        args.append(category)
    if group:
        clauses.append("o.category=any(%s)")
        args.append(["job", "internship"] if group == "employment" else ["course", "hackathon"])
    if city:
        aliases = next((values for values in CITY_GROUPS if city_key(city) == values[0]), (city,))
        clauses.append("o.data->>'city' ilike any(%s)")
        args.append([f"%{value}%" for value in aliases])
    if workplace:
        clauses.append("o.data->>'workplace'=%s")
        args.append(workplace)
    with get_conn() as conn:
        snapshot = context(conn, user["id"]) if user else None
        if snapshot and (category or group) and not personalized:
            # Selecting a category is explicit exploration for this request,
            # without silently changing the user's persisted preferences.
            selected = [category] if category else ["job", "internship"] if group == "employment" else ["course", "hackathon"]
            snapshot = snapshot.model_copy(update={"preferences": snapshot.preferences.model_copy(update={"categories": selected})})
        # Bounded pilot candidate pool; filter before this cap. Expose truncation.
        rows = conn.execute("select o.* from opportunities o where " + " and ".join(clauses) + " order by o.last_seen_at desc,o.id limit 2001", args).fetchall()
        bounded = len(rows) > 2000
        from app.recommendations import deterministic_match
        cached = conn.execute("select opportunity_id,revision,result from recommendation_results where user_id=%s and context_version=%s",
            (user["id"],snapshot.context_version)).fetchall() if snapshot else []
        results = {(item["opportunity_id"],item["revision"]):item["result"] for item in cached}
        scored = [(row, results.get((row["id"],row["revision"]),deterministic_match(Opportunity(**row["data"]),snapshot))
            if snapshot and not explore else rank(Opportunity(**row["data"]),snapshot,explore=explore)) for row in rows[:2000]]
        if not (saved or history):
            scored = [(row, score) for row, score in scored if not score["excluded"]]
        if personalized:
            # A generic base score is not evidence of a personal match. Public
            # browsing remains available for listings with no known positive fit.
            scored = [(row, score) for row, score in scored if score["eligibility"] != "ineligible" and score.get("classification") in ("strong","potential")]
        if sort == "recommended":
            scored.sort(key=lambda item: (-item[1]["score"], -item[0]["first_seen_at"].timestamp(), str(item[0]["id"])))
            # Deterministic exploration slot: one in every six recommendations.
            if snapshot and snapshot.preferences.exploration and not explore and len(scored) > 6:
                diverse = sorted(scored, key=lambda item: (-item[0]["first_seen_at"].timestamp(), str(item[0]["id"])))
                pick = next((item for item in diverse if item not in scored[:5]), None)
                if pick:
                    scored.remove(pick)
                    scored.insert(5, pick)
        elif sort == "deadline":
            scored.sort(key=lambda item: (str(item[0]["deadline"] or "9999-12-31"), str(item[0]["id"])))
        else:
            scored.sort(key=lambda item: (-item[0]["first_seen_at"].timestamp(), str(item[0]["id"])))
        start = (page - 1) * page_size
        items = [serialize(conn, row, snapshot, user["id"] if user else None, explore) for row, _ in scored[start:start + page_size]]
        last = conn.execute("select max(last_success_at) as last from sources where enabled").fetchone()["last"]
        partial = conn.execute("select count(*) as n from sources where enabled and status not in ('ok','unchecked')").fetchone()["n"]
        settings = get_settings()
        ai = conn.execute("""select case when requests>=%s or reserved_tokens>=%s
            then (current_date+1)::timestamptz else blocked_until end as blocked_until
            from ai_usage where day=current_date""", (settings.ai_daily_requests, settings.ai_daily_tokens)).fetchone()
    return {"items": items, "page": page, "page_size": page_size, "total": len(scored), "has_more": start + page_size < len(scored),
            "candidate_pool_limited": bounded, "context_version": snapshot.context_version if snapshot else None, "personalized": personalized,
            "last_checked_at": last, "partial_sources": partial > 0, "ai_deferred_until": ai["blocked_until"] if ai else None}


@router.get("/opportunities/{opportunity_id}")
def detail(opportunity_id: UUID, user: OptionalUser, response: Response):
    response.headers["Cache-Control"] = "no-store"
    with get_conn() as conn:
        row = conn.execute("select * from opportunities where id=%s and status in ('published','expired')", (opportunity_id,)).fetchone()
        if not row:
            raise HTTPException(404, "შესაძლებლობა ვერ მოიძებნა")
        snapshot = context(conn, user["id"]) if user else None
        return serialize(conn, row, snapshot, user["id"] if user else None)


@router.post("/opportunities/{opportunity_id}/feedback")
def record_feedback(opportunity_id: UUID, body: FeedbackIn, user: User):
    with get_conn() as conn:
        return feedback(conn, user["id"], opportunity_id, body)


@router.get("/me/notifications")
def inbox(user: User, response: Response, page: int = Query(default=1, ge=1, le=10000)):
    response.headers["Cache-Control"] = "no-store"
    if not user["notification_preferences"].get("inbox", True):
        return {"items": [], "has_more": False}
    with get_conn() as conn:
        rows = conn.execute("""select n.*,o.canonical_url as url,o.status as opportunity_status,
             e.state as email_status from notifications n join opportunities o on o.id=n.opportunity_id
             left join email_outbox e on e.notification_id=n.id and e.purpose='match'
             where n.user_id=%s and n.cancelled_at is null and n.available_at<=clock_timestamp()
             order by n.available_at desc,n.id limit 31 offset %s""", (user["id"], (page - 1) * 30)).fetchall()
    return {"items": rows[:30], "has_more": len(rows) > 30}


@router.post("/me/notifications/{notification_id}/read")
def read_notification(notification_id: UUID, user: User):
    with get_conn() as conn:
        row = conn.execute("update notifications set read_at=coalesce(read_at,clock_timestamp()) where id=%s and user_id=%s returning id", (notification_id, user["id"])).fetchone()
        if not row:
            raise HTTPException(404, "შეტყობინება ვერ მოიძებნა")
    return {"ok": True}
