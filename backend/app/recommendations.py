"""One catalog search/matching pipeline for manual and scheduled discovery."""
from datetime import datetime, timezone
import json

from psycopg.types.json import Jsonb

from app.accounts import context
from app.ai import DeferredAI, generate
from app.config import get_settings
from app.contracts import Opportunity, SemanticMatch
from app.cv import cv_excerpt
from app.db import get_conn
from app.matching import rank, preference_overlap, positive_text


def deterministic_match(data, snapshot):
    result = rank(data, snapshot)
    # With an explicit career direction, a city/format match alone is inadequate.
    if (snapshot.preferences.career_preferences or snapshot.preferences.desired_roles) and not any(
            result["components"].get(key) for key in ("desired_roles", "career_preferences")) and not result["excluded"]:
        result["classification"] = "insufficient_information"
    result["ai_status"] = "pending" if snapshot.preferences.ai_personalization else "disabled"
    return result


def evaluated_match(conn, row, snapshot):
    result = deterministic_match(Opportunity(**row["data"]), snapshot)
    cached = conn.execute("""select result from recommendation_results where user_id=%s and opportunity_id=%s
        and context_version=%s and revision=%s""", (snapshot.user_id, row["id"], snapshot.context_version, row["revision"])).fetchone()
    return cached["result"] if cached else result


def ai_context(snapshot, data):
    prefs = snapshot.preferences.model_dump(mode="json")
    # No user identity, contact fields, raw feedback, or entire CV is transmitted.
    return {"preferences": prefs, "cv_relevant_excerpt": cv_excerpt(snapshot, data),
        "cv_literal_mentions": snapshot.cv_facts if snapshot.preferences.cv_ai_consent else {},
        "feedback": [{"action": item["action"], "reason": item["reason"]} for item in snapshot.recent_feedback[:10]],
        "saved_titles": [item["title"] for item in snapshot.saved_opportunities]}


def apply_semantic(match, output):
    result = dict(match)
    result["ai_status"] = "ready"
    if match["excluded"] or match["eligibility"] == "ineligible":
        return result
    result["classification"] = output.fit
    result["reasons"] = [statement.text for statement in output.reasons]
    result["caveats"] = list(dict.fromkeys(match["caveats"] + [statement.text for statement in output.caveats]))[:6]
    result["evidence"] = output.model_dump(mode="json")
    result["explanation_source"] = "gemini_grounded"
    if output.fit in ("strong", "potential"):
        result["score"] = max(match["score"], 75 if output.fit == "strong" else 55)
    if output.fit == "strong" and (match["eligibility"] == "unknown" or match["caveats"]):
        result["classification"] = "potential"
    return result


def store_result(conn, snapshot, row, match):
    # A late worker cannot attach output to a newer profile revision.
    conn.execute("""insert into recommendation_results(user_id,opportunity_id,context_version,revision,result)
        select id,%s,%s,%s,%s from users where id=%s and context_version=%s
        on conflict (user_id,opportunity_id,context_version,revision) do update
        set result=excluded.result,evaluated_at=clock_timestamp()
        where recommendation_results.result->>'ai_status' is distinct from 'ready' or excluded.result->>'ai_status'='ready'""",
        (row["id"], snapshot.context_version, row["revision"], Jsonb(match), snapshot.user_id, snapshot.context_version))


def search_catalog(user_id, *, manual=False, job=None):
    run_id = None
    with get_conn() as conn:
        user = conn.execute("select * from users where id=%s", (user_id,)).fetchone()
        if not user:
            return {"status": "account_deleted", "items": []}
        snapshot = context(conn, user_id)
        if job and job["payload"].get("context_version") != snapshot.context_version:
            return {"status":"superseded_context","items":[]}
        if manual:
            run_id = conn.execute("insert into search_runs(user_id,context_version) values (%s,%s) returning id", (user_id, snapshot.context_version)).fetchone()["id"]
    try:
        with get_conn() as conn:
            rows = conn.execute("""select o.* from opportunities o where o.status='published'
                and (o.deadline is null or o.deadline >= (clock_timestamp() at time zone 'Asia/Tbilisi')::date)
                and not exists(select 1 from user_opportunities u where u.user_id=%s and u.opportunity_id=o.id and u.dismissed)
                order by o.first_seen_at desc,o.id limit 2001""", (user_id,)).fetchall()
            saved_results = conn.execute("select opportunity_id,revision,result from recommendation_results where user_id=%s and context_version=%s",
                (user_id, snapshot.context_version)).fetchall()
            cache = {(row["opportunity_id"], row["revision"]): row["result"] for row in saved_results}
            sources = conn.execute("select id,status,last_success_at,next_fetch_at,last_error from sources where enabled and connector<>'manual'").fetchall()
        pairs = [(row, cache.get((row["id"], row["revision"]), deterministic_match(Opportunity(**row["data"]), snapshot))) for row in rows[:2000]]
        pairs.sort(key=lambda pair: (-pair[1]["score"], str(pair[0]["id"])))
        deferred = None
        if job and snapshot.preferences.ai_personalization:
            # Lexical retrieval + deterministic ranking, then bounded semantic judgment.
            eligible = [(row, match) for row, match in pairs if not match["excluded"] and match["eligibility"] != "ineligible" and match.get("ai_status") != "ready"]
            eligible.sort(key=lambda pair: (-len(preference_overlap(positive_text(snapshot.preferences.career_preferences),
                pair[0]["data"].get("description", ""))), -pair[1]["score"]))
            selected_ids = job.get("checkpoint",{}).get("semantic_candidate_ids")
            if selected_ids is None:
                selected_ids = [str(row["id"]) for row,_ in eligible[:get_settings().semantic_candidates]]
                with get_conn() as conn:
                    conn.execute("update jobs set checkpoint=checkpoint||%s where id=%s and state='running'", (Jsonb({"semantic_candidate_ids":selected_ids}),job["id"]))
            for row, match in [(row,match) for row,match in eligible if str(row["id"]) in selected_ids]:
                data = Opportunity(**row["data"])
                try:
                    # Local ranking may use a CV without external-processing
                    # consent. Its reasons/components are also derived CV data.
                    provider_snapshot = snapshot if snapshot.preferences.cv_ai_consent else snapshot.model_copy(
                        update={"cv_text": "", "cv_facts": {}})
                    output = generate("semantic", {"context": ai_context(snapshot, data), "opportunity_id": str(row["id"]),
                        "opportunity": data.model_dump(mode="json"), "deterministic_match": deterministic_match(data, provider_snapshot), "language": user.get("locale", "ka")},
                        SemanticMatch, f"semantic:{user_id}:{snapshot.context_version}:{row['id']}:{row['revision']}:{user.get('locale', 'ka')}",
                        job_id=job["id"], opportunity_id=row["id"], user_id=user_id, context_version=snapshot.context_version)
                    replacement = apply_semantic(match, output)
                    match.clear()
                    match.update(replacement)
                except DeferredAI as error:
                    match["ai_status"] = "deferred"
                    match["ai_error_category"] = error.category
                    deferred = error
                    break
        with get_conn() as conn:
            current = conn.execute("select context_version from users where id=%s for update", (user_id,)).fetchone()
            if not current or current["context_version"] != snapshot.context_version:
                if run_id and current:
                    conn.execute("update search_runs set status='failed',metadata=%s,completed_at=clock_timestamp() where id=%s", (Jsonb({"error_category": "context_changed"}), run_id))
                return {"status": "context_changed", "search_id": str(run_id) if run_id else None, "items": []}
            for row, match in pairs:
                store_result(conn, snapshot, row, match)
            matched = [(row, match) for row, match in pairs if match["classification"] in ("strong", "potential") and not match["excluded"] and match["eligibility"] != "ineligible"]
            matched.sort(key=lambda pair: (-pair[1]["score"], str(pair[0]["id"])))
            now = datetime.now(timezone.utc)
            stale = any(not source["last_success_at"] or (now-source["last_success_at"]).total_seconds() > get_settings().discovery_interval_seconds*2 for source in sources)
            partial = not sources or stale or any(source["status"] != "ok" for source in sources) or len(rows)>2000
            semantic_incomplete = snapshot.preferences.ai_personalization and any(match.get("ai_status") != "ready" for _,match in pairs if not match["excluded"])
            partial = partial or semantic_incomplete
            status = "partial" if partial else "completed"
            metadata = {"retrieval": "collected_catalog", "live_source_refresh": False, "sources": sources,
                "candidate_pool_limited": len(rows)>2000, "candidates_evaluated": min(2000,len(rows)),
                "ai_status": "disabled" if not snapshot.preferences.ai_personalization else "deferred" if deferred else "ready" if all(match.get("ai_status")=="ready" for _,match in matched) and matched else "pending",
                "no_results": not bool(matched), "context_version": snapshot.context_version}
            metadata["semantic_evaluation_limited"] = semantic_incomplete
            metadata["no_results_reason"] = ("partial_or_unassessed_catalog" if partial else "none_in_evaluated_catalog") if not matched else None
            if run_id:
                conn.execute("update search_runs set status=%s,result_count=%s,metadata=%s,completed_at=clock_timestamp() where id=%s",
                    (status,len(matched),Jsonb(metadata,dumps=lambda value: json.dumps(value,default=str)),run_id))
                from app.accounts import request_ranking
                request_ranking(conn, user_id, snapshot.context_version)
            from app.summaries import get_summary
            for row, _ in matched[:3]:
                get_summary(conn,row,user.get("locale","ka"))
            items = [{"id": str(row["id"]), "url": row["canonical_url"], "revision": row["revision"], "data": row["data"],
                "match": match, "summary_url": f"/api/opportunities/{row['id']}/summary?language={user.get('locale','ka')}"} for row,match in matched[:30]]
        if deferred:
            raise deferred  # Persist deterministic work before bounded queue retry.
        return {"search_id": str(run_id) if run_id else None, "status": status, "items": items, "total":len(matched), **metadata}
    except Exception as error:
        if run_id:
            with get_conn() as conn:
                conn.execute("update search_runs set status='failed',metadata=%s,completed_at=clock_timestamp() where id=%s",
                    (Jsonb({"error_category":type(error).__name__}),run_id))
        raise
