"""Deterministic eligibility/ranking and bounded reversible preference memory."""
from datetime import datetime, timezone
import unicodedata
import re

from fastapi import HTTPException
from psycopg.types.json import Jsonb

from app.accounts import request_ranking
from app.contracts import FeedbackIn, InferredPreference, Opportunity, UserPreferenceContext


def normalized(value):
    return unicodedata.normalize("NFKC", str(value or "")).strip().casefold()


CITY_GROUPS = (("ქუთაისი", "kutaisi"), ("თბილისი", "tbilisi"), ("ბათუმი", "batumi"))
LANGUAGE_GROUPS = (("ქართული", "georgian", "ka"), ("ინგლისური", "english", "en"), ("რუსული", "russian", "ru"))
FIELD_GROUPS = (("სამართალი", "law", "legal"), ("დიზაინი", "design"), ("ფინანსები", "finance"),
                ("ბიზნესი", "business"), ("მარკეტინგი", "marketing"), ("it", "ინფორმაციული ტექნოლოგიები", "კომპიუტერული მეცნიერება", "computer science"))
ROLE_GROUPS = (("software", "developer", "programmer", "დეველოპერ", "პროგრამისტ"),
               ("tutor", "teacher", "მასწავლებ", "რეპეტიტორ"),
               ("sales", "გაყიდვ"), ("accountant", "accounting", "ბუღალტერ"),
               ("designer", "დიზაინერ"), ("marketing", "მარკეტინგ"))
STOP_WORDS = {"want", "looking", "work", "with", "would", "like", "job", "and", "the", "for", "that", "this", "role", "მინდა", "ვეძებ", "სამუშაო", "და", "ან", "რომ", "ვარ"}


def tokens(value):
    return {word for word in re.findall(r"[\w+#.]{3,}", normalized(value)) if word not in STOP_WORDS}


def preference_overlap(preference, target):
    shared = tokens(preference) & tokens(target)
    aliases = [group[0] for group in ROLE_GROUPS if any(term in normalized(preference) for term in group)
               and any(term in normalized(target) for term in group)]
    return sorted(shared | set(aliases))


def positive_text(text):
    # Conservative local retrieval only. Negated clauses require semantic analysis;
    # they never become positive lexical preference evidence.
    return " ".join(part for part in re.split(r"[.!?;\n,]", text)
                    if not re.search(r"\b(no|not|never|avoid|without|don't)\b|არ\s|არა|გამორიცხ|არასასურველ", normalized(part)))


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
    if opportunity.category in ("job","internship") and opportunity.experience_years is None and not opportunity.experience:
        caveats.append("გამოცდილების მოთხოვნა წყაროში უცნობია")
    title_context = " ".join([opportunity.title, opportunity.field or "", opportunity.industry or ""])
    for dimension, values, actual in (("excluded_role", prefs.excluded_roles, opportunity.title),
        ("excluded_industry", prefs.excluded_industries, opportunity.industry),
        ("excluded_workplace", prefs.excluded_workplaces, opportunity.workplace)):
        if actual and any(normalized(value) in normalized(actual) or
                          (dimension == "excluded_role" and preference_overlap(value,actual)) for value in values):
            rejected.append(dimension)
            caveats.append("გამორიცხული პირობა: " + dimension)
        elif values and (not actual or actual == "unknown"):
            eligibility = "unknown"
            caveats.append("გამორიცხვის შესამოწმებლად წყაროს ინფორმაცია აკლია: " + dimension)
    if opportunity.city and city_key(opportunity.city) in {city_key(value) for value in prefs.excluded_cities}:
        rejected.append("excluded_city")
    elif prefs.excluded_cities and not opportunity.city and opportunity.workplace != "remote":
        eligibility = "unknown"
        caveats.append("გამორიცხული ქალაქის შესამოწმებლად წყაროს ინფორმაცია აკლია")
    role_fit = preference_overlap(" ".join(prefs.desired_roles), title_context) if prefs.desired_roles else []
    if role_fit:
        score += 30
        components["desired_roles"] = 30
        reasons.append("სასურველი როლი: " + ", ".join(role_fit[:3]))
    elif prefs.desired_roles and prefs.strict_roles:
        rejected.append("desired_roles")
    free_fit = preference_overlap(positive_text(prefs.career_preferences), title_context)
    if free_fit:
        points = 0 if role_fit else 25
        score += points
        components["career_preferences"] = points
        reasons.append("თქვენი აღწერილი ინტერესი: " + ", ".join(free_fit[:3]))
    elif prefs.career_preferences:
        caveats.append("თავისუფალი ტექსტის სრული შესაბამისობა სემანტიკურ შეფასებას საჭიროებს")
    if opportunity.category not in prefs.categories and not explore:
        rejected.append("category")
    if opportunity.student_eligibility == "unknown":
        caveats.append("სტუდენტის დასაშვებობა წყაროში დაზუსტებული არ არის")
    if prefs.experience_years is None and "experience" in prefs.hard_constraints and prefs.preference_modes.get("experience") != "any":
        caveats.append("გამოცდილების აუცილებელი პირობის შესაფასებლად პროფილში მონაცემი აკლია")
        eligibility = "unknown"
    if opportunity.student_eligibility == "ineligible" and prefs.student_status == "student":
        eligibility = "ineligible"
        caveats.append("წყარო მოქმედ სტუდენტს არ უშვებს")
        if "student" in prefs.hard_constraints:
            rejected.append("student")

    def compare(dimension, selected, actual, points, label, matched=None):
        nonlocal score, eligibility
        if prefs.preference_modes.get(dimension) in ("any", "unknown"):
            return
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

    compare("field", [prefs.study_field] if prefs.study_field and not (prefs.desired_roles or prefs.career_preferences) else [], opportunity.field, 25, "მიმართულება",
            alias_key(prefs.study_field, FIELD_GROUPS) == alias_key(opportunity.field, FIELD_GROUPS))
    compare("city", prefs.cities, opportunity.city, 15, "ქალაქი",
            opportunity.workplace == "remote" or bool({city_key(value) for value in (opportunity.city or "").split(",")} & {city_key(c) for c in prefs.cities}))
    compare("workplace", prefs.workplaces, opportunity.workplace, 10, "სამუშაო ფორმატი")
    compare("schedule", [prefs.schedule] if prefs.schedule else [], opportunity.schedule, 10, "განრიგი",
            schedule_key(prefs.schedule) in schedule_key(opportunity.schedule))
    compare("experience", ["experience"] if prefs.experience_years is not None else [], opportunity.experience_years, 5,
            "გამოცდილება", opportunity.experience_years is not None and prefs.experience_years is not None and opportunity.experience_years <= prefs.experience_years)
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
    cv_common = {normalized(v) for v in snapshot.cv_facts.get("skill_mentions", [])} & {normalized(v) for v in opportunity.skills}
    if cv_common - common:
        points = min(8, len(cv_common - common) * 2)
        score += points
        components["cv_mentions"] = points
        reasons.append("CV-ში ნახსენებია: " + ", ".join(sorted(cv_common - common)[:3]))
        caveats.append("CV-ში ხსენება ცოდნის დონეს არ ადასტურებს")
    cv_role = preference_overlap(snapshot.cv_text, opportunity.title) if snapshot.cv_text and not (prefs.desired_roles or prefs.career_preferences) else []
    if cv_role:
        score += 5
        components["cv_context"] = 5
        reasons.append("CV-ის პროფესიული ტექსტი უკავშირდება ვაკანსიის სათაურს")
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
            explicit = {"field": prefs.study_field or prefs.desired_roles or prefs.career_preferences, "schedule": prefs.schedule, "salary": prefs.salary_min_gel, "workplace": bool(prefs.workplaces)}[memory.dimension]
            actual = {"field": opportunity.field, "schedule": opportunity.schedule, "salary": opportunity.salary, "workplace": opportunity.workplace}[memory.dimension]
            if not explicit and normalized(actual) == normalized(memory.value):
                delta = round(memory.weight * 20 * max(0, 1 - age / 90))
                components["feedback"] = components.get("feedback", 0) + delta
        if components.get("feedback"):
            components["feedback"] = max(-5,min(5,components["feedback"]))
            score += components["feedback"]
            reasons.append("გათვალისწინებულია თქვენი წინა შეფასებები; მეხსიერების განულება შეგიძლიათ")
    if rejected:
        eligibility = "ineligible"
    classification = "incompatible" if rejected or eligibility == "ineligible" else "strong" if score >= 70 and not caveats else "potential" if score > 25 else "insufficient_information"
    return {"score": max(0, min(100, score)), "components": components, "reasons": reasons[:4], "caveats": caveats[:4],
            "eligibility": eligibility, "excluded": bool(rejected), "excluded_by": rejected, "classification": classification,
            "score_kind": "ranking_points_not_probability", "explanation_source": "deterministic"}


# Unsaving/opening is not a rejection or a request to review again. Only Restore
# explicitly returns an item to discovery; immutable feedback supplies legacy state.
REVIEW_ACTION_SQL = """coalesce((select f.action from feedback_events f
    where f.user_id=u.user_id and f.opportunity_id=u.opportunity_id
      and f.action in ('save','helpful','not_helpful','dismiss','restore')
    order by f.occurred_at desc,f.id desc limit 1), '')"""
UNREVIEWED_SQL = """not exists (select 1 from user_opportunities u
    where u.user_id=%s and u.opportunity_id=o.id and
    (u.saved or u.dismissed or """ + REVIEW_ACTION_SQL + """ in ('save','helpful','not_helpful','dismiss')))"""


def opportunity_state(conn, user_id, opportunity_id):
    row = conn.execute("""select saved,dismissed,opened_at,
        (saved or dismissed or """ + REVIEW_ACTION_SQL + """ in ('save','helpful','not_helpful','dismiss')) as reviewed
        from user_opportunities u where user_id=%s and opportunity_id=%s""", (user_id, opportunity_id)).fetchone() if user_id else None
    return row or {"saved": False, "dismissed": False, "opened_at": None, "reviewed": False}


def feedback(conn, user_id, opportunity_id, body: FeedbackIn):
    # All feedback/profile mutations lock the same user row. No stale summary overwrites.
    user = conn.execute("select * from users where id=%s for update", (user_id,)).fetchone()
    if not user:
        raise HTTPException(401, "ანგარიში აღარ არსებობს")
    opportunity = conn.execute("select * from opportunities where id=%s and status in ('published','expired')", (opportunity_id,)).fetchone()
    if not opportunity:
        raise HTTPException(404, "შესაძლებლობა ვერ მოიძებნა")
    old = conn.execute("select user_id,opportunity_id,action,reason,notes from feedback_events where id=%s", (body.event_id,)).fetchone()
    if old:
        if old["user_id"] != user_id or old["opportunity_id"] != opportunity_id or old["action"] != body.action or old["reason"] != body.reason or old["notes"] != body.notes:
            raise HTTPException(409, "მოთხოვნის იდენტიფიკატორი უკვე გამოყენებულია")
        return {"ok": True, "context_version": user["context_version"], "duplicate": True,
                "state": opportunity_state(conn, user_id, opportunity_id)}
    version = user["context_version"] + 1
    event = conn.execute("insert into feedback_events(id,user_id,opportunity_id,action,reason,context_version,notes,vacancy_context) values (%s,%s,%s,%s,%s,%s,%s,%s) returning *",
                        (body.event_id, user_id, opportunity_id, body.action, body.reason, version, body.notes,
                         Jsonb({"revision": opportunity["revision"], "url": opportunity["canonical_url"], "data": opportunity["data"]}))).fetchone()
    conn.execute("insert into user_opportunities(user_id,opportunity_id) values (%s,%s) on conflict do nothing", (user_id, opportunity_id))
    if body.action in ("save", "unsave"):
        conn.execute("update user_opportunities set saved=%s,updated_at=clock_timestamp() where user_id=%s and opportunity_id=%s", (body.action == "save", user_id, opportunity_id))
    if body.action in ("dismiss", "restore"):
        conn.execute("update user_opportunities set dismissed=%s,updated_at=clock_timestamp() where user_id=%s and opportunity_id=%s", (body.action == "dismiss", user_id, opportunity_id))
    if body.action in ("dismiss", "not_helpful"):
        # Explicit rejection and a bookmark cannot coexist. Retain the event history.
        conn.execute("update user_opportunities set saved=false,dismissed=true where user_id=%s and opportunity_id=%s", (user_id, opportunity_id))
    elif body.action in ("save", "helpful"):
        conn.execute("update user_opportunities set dismissed=false where user_id=%s and opportunity_id=%s", (user_id, opportunity_id))
    if body.action == "open_original":
        conn.execute("update user_opportunities set opened_at=clock_timestamp(),updated_at=clock_timestamp() where user_id=%s and opportunity_id=%s", (user_id, opportunity_id))
    data = Opportunity(**opportunity["data"])
    inferred = list(user["inferred"])
    dimension = {"not_my_field": "field", "hours": "schedule", "pay": "salary"}.get(body.reason)
    if body.action in ("helpful", "save") and not body.reason:
        dimension = "field"
    if body.action in ("restore", "unsave", "dismiss", "not_helpful"):
        # Reversal removes derived signals for this opportunity while keeping events.
        ids = conn.execute("select id::text from feedback_events where user_id=%s and opportunity_id=%s", (user_id, opportunity_id)).fetchall()
        inferred = [m for m in inferred if m["event_id"] not in {r["id"] for r in ids}]
    if dimension and body.action in ("dismiss", "not_helpful", "helpful", "save"):
        value = {"field": data.field, "schedule": data.schedule, "salary": data.salary}.get(dimension)
        if value:
            # Repeated save/reject events cannot accumulate unlimited weight for
            # one attribute; original events still remain in the audit history.
            inferred = [m for m in inferred if not (m["dimension"] == dimension and normalized(m["value"]) == normalized(value))]
            memory = InferredPreference(dimension=dimension, value=value[:200], weight=0.15 if body.action in ("helpful", "save") else -0.2,
                                        event_id=body.event_id, occurred_at=event["occurred_at"])
            inferred.append(memory.model_dump(mode="json"))
    conn.execute("update users set inferred=%s,context_version=%s where id=%s", (Jsonb(inferred[-30:]), version, user_id))
    request_ranking(conn, user_id, version)
    return {"ok": True, "context_version": version, "duplicate": False,
            "state": opportunity_state(conn, user_id, opportunity_id)}
