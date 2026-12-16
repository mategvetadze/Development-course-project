"""Deterministic eligibility/ranking and bounded reversible preference memory."""
from datetime import datetime, timezone
import unicodedata

from fastapi import HTTPException
from psycopg.types.json import Jsonb

from app.accounts import context, request_ranking
from app.contracts import FeedbackIn, InferredPreference, Opportunity, UserPreferenceContext


def normalized(value):
    return unicodedata.normalize("NFKC", str(value or "")).strip().casefold()


CITY_GROUPS = (("ქუთაისი", "kutaisi"), ("თბილისი", "tbilisi"), ("ბათუმი", "batumi"))
LANGUAGE_GROUPS = (("ქართული", "georgian", "ka"), ("ინგლისური", "english", "en"), ("რუსული", "russian", "ru"))
FIELD_GROUPS = (("სამართალი", "law", "legal"), ("დიზაინი", "design"), ("ფინანსები", "finance"),
                ("ბიზნესი", "business"), ("მარკეტინგი", "marketing"), ("it", "ინფორმაციული ტექნოლოგიები", "კომპიუტერული მეცნიერება", "computer science"))


def alias_key(value, groups):
    value = normalized(value)
    return next((group[0] for group in groups if value in group), value)


def schedule_key(value):
    value = normalized(value)
    for aliases, canonical in ((("ნახევარი განაკვეთი", "part time", "part-time"), "part-time"),
                               (("სრული განაკვეთი", "full time", "full-time"), "full-time")):
        for alias in aliases:
            value = value.replace(alias, canonical)
    return value


def city_key(value):
    value = normalized(value)
    return next((group[0] for group in CITY_GROUPS if value in group), value)


def rank(opportunity: Opportunity, snapshot: UserPreferenceContext | None, *, explore=False):
    score = 25
    components = {"base": 25}
    reasons, caveats, rejected = [], [], []
    eligibility = "unknown" if opportunity.student_eligibility == "unknown" else "eligible"
    if not snapshot:
        return {"score": score, "components": components, "reasons": [], "caveats": ["შესაბამისობისთვის შეავსეთ პროფილი"], "eligibility": "unknown", "excluded": False}
    prefs = snapshot.preferences
    if opportunity.category not in prefs.categories and not explore:
        rejected.append("category")
    if opportunity.student_eligibility == "unknown":
        caveats.append("სტუდენტის დასაშვებობა წყაროში დაზუსტებული არ არის")
    if opportunity.student_eligibility == "ineligible" and prefs.student_status == "student":
        eligibility = "ineligible"
        caveats.append("წყარო მოქმედ სტუდენტს არ უშვებს")
        if "student" in prefs.hard_constraints:
            rejected.append("student")

    def compare(dimension, selected, actual, points, label, matched=None):
        nonlocal score, eligibility
        if not selected:
            return
        if actual is None or actual == "" or actual == "unknown":
            if dimension in prefs.hard_constraints:
                caveats.append(label + ": წყაროში უცნობია")
                if eligibility != "ineligible":
                    eligibility = "unknown"
            return
        match = matched if matched is not None else normalized(actual) in {normalized(v) for v in selected}
        if match:
            score += points
            components[dimension] = points
            reasons.append(label + ": ემთხვევა თქვენს არჩევანს")
        elif dimension in prefs.hard_constraints:
            rejected.append(dimension)
            eligibility = "ineligible"
            caveats.append(label + ": არ ემთხვევა აუცილებელ პირობას")

    compare("field", [prefs.study_field] if prefs.study_field else [], opportunity.field, 25, "მიმართულება",
            alias_key(prefs.study_field, FIELD_GROUPS) == alias_key(opportunity.field, FIELD_GROUPS))
    compare("city", prefs.cities, opportunity.city, 15, "ქალაქი",
            opportunity.workplace == "remote" or bool({city_key(value) for value in (opportunity.city or "").split(",")} & {city_key(c) for c in prefs.cities}))
    compare("workplace", prefs.workplaces, opportunity.workplace, 10, "სამუშაო ფორმატი")
    compare("schedule", [prefs.schedule] if prefs.schedule else [], opportunity.schedule, 10, "განრიგი",
            schedule_key(prefs.schedule) in schedule_key(opportunity.schedule))
    compare("experience", ["experience"], opportunity.experience_years if opportunity.experience_years is not None else None, 5,
            "გამოცდილება", opportunity.experience_years is not None and opportunity.experience_years <= prefs.experience_years)
    compare("salary", ["salary"] if prefs.salary_min_gel is not None else [], opportunity.salary_min_gel, 5, "მინიმალური ანაზღაურება",
            opportunity.salary_min_gel is not None and opportunity.salary_min_gel >= (prefs.salary_min_gel or 0))
    compare("language", prefs.languages, ",".join(opportunity.languages), 5, "ენა",
            {alias_key(v, LANGUAGE_GROUPS) for v in opportunity.languages}.issubset({alias_key(v, LANGUAGE_GROUPS) for v in prefs.languages}))
    if opportunity.organization and normalized(opportunity.organization) in {normalized(v) for v in prefs.preferred_employers}:
        score += 10
        components["employer"] = 10
        reasons.append("ორგანიზაცია თქვენს სასურველ სიაშია")
    common = {normalized(v) for v in prefs.skills} & {normalized(v) for v in opportunity.skills}
    if common:
        points = min(15, len(common) * 5)
        score += points
        components["skills"] = points
        reasons.append("უნარები: " + ", ".join(sorted(common)[:3]))
    interests = {normalized(v) for v in prefs.interests}
    if opportunity.category in ("course", "hackathon") and interests and any(v in normalized(opportunity.topic) for v in interests):
        score += 15
        components["interests"] = 15
        reasons.append("თემა თქვენს ინტერესებს ემთხვევა")
    # Explicit preferences always take precedence over inferred signals.
    if not explore:
        for memory in snapshot.inferred:
            age = (datetime.now(timezone.utc) - memory.occurred_at).total_seconds() / 86400
            if age > 90:
                continue
            explicit = {"field": prefs.study_field, "schedule": prefs.schedule, "salary": prefs.salary_min_gel, "workplace": bool(prefs.workplaces)}[memory.dimension]
            actual = {"field": opportunity.field, "schedule": opportunity.schedule, "salary": opportunity.salary, "workplace": opportunity.workplace}[memory.dimension]
            if not explicit and normalized(actual) == normalized(memory.value):
                delta = round(memory.weight * 20 * max(0, 1 - age / 90))
                score += delta
                components["feedback"] = components.get("feedback", 0) + delta
        if components.get("feedback"):
            reasons.append("გათვალისწინებულია თქვენი წინა შეფასებები; მეხსიერების განულება შეგიძლიათ")
    if rejected:
        eligibility = "ineligible"
    return {"score": max(0, min(100, score)), "components": components, "reasons": reasons[:4], "caveats": caveats[:4],
            "eligibility": eligibility, "excluded": bool(rejected), "excluded_by": rejected}


def feedback(conn, user_id, opportunity_id, body: FeedbackIn):
    # All feedback/profile mutations lock the same user row. No stale summary overwrites.
    user = conn.execute("select * from users where id=%s for update", (user_id,)).fetchone()
    if not user:
        raise HTTPException(401, "ანგარიში აღარ არსებობს")
    opportunity = conn.execute("select * from opportunities where id=%s and status in ('published','expired')", (opportunity_id,)).fetchone()
    if not opportunity:
        raise HTTPException(404, "შესაძლებლობა ვერ მოიძებნა")
    old = conn.execute("select user_id,opportunity_id,action,reason from feedback_events where id=%s", (body.event_id,)).fetchone()
    if old:
        if old["user_id"] != user_id or old["opportunity_id"] != opportunity_id or old["action"] != body.action or old["reason"] != body.reason:
            raise HTTPException(409, "მოთხოვნის იდენტიფიკატორი უკვე გამოყენებულია")
        return {"ok": True, "context_version": user["context_version"], "duplicate": True}
    version = user["context_version"] + 1
    event = conn.execute("insert into feedback_events(id,user_id,opportunity_id,action,reason,context_version) values (%s,%s,%s,%s,%s,%s) returning *",
                        (body.event_id, user_id, opportunity_id, body.action, body.reason, version)).fetchone()
    conn.execute("insert into user_opportunities(user_id,opportunity_id) values (%s,%s) on conflict do nothing", (user_id, opportunity_id))
    if body.action in ("save", "unsave"):
        conn.execute("update user_opportunities set saved=%s,updated_at=clock_timestamp() where user_id=%s and opportunity_id=%s", (body.action == "save", user_id, opportunity_id))
    if body.action in ("dismiss", "restore"):
        conn.execute("update user_opportunities set dismissed=%s,updated_at=clock_timestamp() where user_id=%s and opportunity_id=%s", (body.action == "dismiss", user_id, opportunity_id))
    if body.action == "open_original":
        conn.execute("update user_opportunities set opened_at=clock_timestamp(),updated_at=clock_timestamp() where user_id=%s and opportunity_id=%s", (user_id, opportunity_id))
    data = Opportunity(**opportunity["data"])
    inferred = list(user["inferred"])
    dimension = {"not_my_field": "field", "hours": "schedule", "pay": "salary"}.get(body.reason)
    if body.action in ("helpful", "save") and not body.reason:
        dimension = "field"
    if body.action in ("restore", "unsave"):
        # Reversal removes derived signals for this opportunity while keeping events.
        ids = conn.execute("select id::text from feedback_events where user_id=%s and opportunity_id=%s", (user_id, opportunity_id)).fetchall()
        inferred = [m for m in inferred if m["event_id"] not in {r["id"] for r in ids}]
    elif dimension and body.action in ("dismiss", "not_helpful", "helpful", "save"):
        value = {"field": data.field, "schedule": data.schedule, "salary": data.salary}.get(dimension)
        if value:
            memory = InferredPreference(dimension=dimension, value=value[:200], weight=0.15 if body.action in ("helpful", "save") else -0.2,
                                        event_id=body.event_id, occurred_at=event["occurred_at"])
            inferred.append(memory.model_dump(mode="json"))
    conn.execute("update users set inferred=%s,context_version=%s where id=%s", (Jsonb(inferred[-30:]), version, user_id))
    request_ranking(conn, user_id, version)
    return {"ok": True, "context_version": version, "duplicate": False}
