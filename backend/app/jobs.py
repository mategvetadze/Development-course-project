"""PostgreSQL durable queue. Leases recover crashes; handlers must be idempotent."""
from datetime import datetime, timezone
import random
import threading
from uuid import uuid4

from psycopg.types.json import Jsonb

from app.ai import DeferredAI, extract_job
from app.config import get_settings
from app.db import get_conn
from app.notifications import EmailDeferred, deliver_email, select_matches
from app.safe_fetch import FetchError
from app.sources import collect_source, seed_registry


def enqueue(conn, kind, key, payload, run_after=None):
    return conn.execute("""insert into jobs(kind,dedupe_key,payload,run_after) values (%s,%s,%s,coalesce(%s,clock_timestamp()))
                           on conflict do nothing returning id""", (kind, key, Jsonb(payload), run_after)).fetchone()


def schedule_due():
    settings = get_settings()
    with get_conn() as conn:
        conn.execute("select pg_advisory_xact_lock(hashtextextended('careercards:schedule',0))")
        seed_registry(conn)
        conn.execute("update sources set interval_seconds=%s where use_default_interval and interval_seconds<>%s", (settings.discovery_interval_seconds, settings.discovery_interval_seconds))
        # Sources schedule globally, never once per user/browser.
        sources = conn.execute("""select * from sources s where enabled and connector<>'manual' and next_fetch_at<=clock_timestamp()
            and not exists (select 1 from jobs j where j.kind='collect' and j.payload->>'source_id'=s.id and j.state in ('pending','running','deferred'))""").fetchall()
        for source in sources:
            enqueue(conn, "collect", f"collect:{source['id']}:{source['next_fetch_at'].isoformat()}", {"source_id": source["id"]})
        watermark = conn.execute("select max(updated_at) as version from opportunities where status='published'").fetchone()["version"]
        for user in conn.execute("select id,context_version from users where onboarding_complete").fetchall():
            enqueue(conn, "rank", f"rank:{user['id']}:{user['context_version']}:{watermark}", {"user_id": str(user["id"]), "context_version": user["context_version"]})
            # A daily notification selection can discover previously capped matches.
            enqueue(conn, "notify", f"notify:{user['id']}:{datetime.now(timezone.utc).date()}:{watermark}:{user['context_version']}", {"user_id": str(user["id"]), "context_version": user["context_version"]})
        pending = conn.execute("select id,next_attempt_at from email_outbox where state='pending' and next_attempt_at<=clock_timestamp() order by created_at limit 100").fetchall()
        for outbox in pending:
            enqueue(conn, "email", f"email:{outbox['id']}:{outbox['next_attempt_at'].isoformat()}", {"outbox_id": str(outbox["id"])})
        # A crashed delivery is ambiguous, never silently sent a second time.
        conn.execute("""update email_outbox set state='uncertain',last_error='worker_stopped_during_send'
                        where state='sending' and sending_started_at<clock_timestamp()-interval '10 minutes'""")
        conn.execute("""update opportunities set status='expired',updated_at=clock_timestamp()
            where status='published' and (deadline < (clock_timestamp() at time zone 'Asia/Tbilisi')::date
            or (data->>'event_end_date' is not null and (data->>'event_end_date')::date < (clock_timestamp() at time zone 'Asia/Tbilisi')::date))""")
        # Absence from a bounded source scan is not evidence of removal. A long
        # unseen posting becomes review-only, rather than falsely called expired.
        conn.execute("""update opportunities set status='review',updated_at=clock_timestamp()
            where status='published' and last_seen_at<clock_timestamp()-%s*interval '1 day'""", (settings.source_stale_days,))
        conn.execute("""update notifications n set cancelled_at=clock_timestamp() from opportunities o
            where n.opportunity_id=o.id and n.available_at>clock_timestamp() and n.cancelled_at is null and o.status<>'published'""")
        conn.execute("""update email_outbox e set state='cancelled' from notifications n
            where e.notification_id=n.id and e.state='pending' and n.cancelled_at is not null""")
        conn.execute("update cv_documents set status='failed',error_category='processing_interrupted',processed_at=clock_timestamp() where status='processing' and uploaded_at<clock_timestamp()-interval '5 minutes'")
        conn.execute("delete from recommendation_results where evaluated_at<clock_timestamp()-interval '90 days'")
        conn.execute("delete from search_runs where created_at<clock_timestamp()-interval '90 days'")
        conn.execute("delete from account_sessions where expires_at<clock_timestamp()")
        conn.execute("delete from account_challenges where expires_at<clock_timestamp()")
        conn.execute("delete from auth_limits where window_start<clock_timestamp()-interval '1 day'")
        conn.execute("delete from ai_cache where role in ('ranking','semantic') and created_at<clock_timestamp()-interval '7 days'")
        conn.execute("""insert into worker_heartbeats(id,last_started_at,next_scan_at) values ('scheduler',clock_timestamp(),clock_timestamp()+%s*interval '1 second')
            on conflict (id) do update set last_started_at=excluded.last_started_at,next_scan_at=excluded.next_scan_at""", (settings.worker_scan_seconds,))


def claim(owner):
    with get_conn() as conn:
        row = conn.execute("""with candidate as (
            select id from jobs where ((state in ('pending','deferred') and run_after<=clock_timestamp())
               or (state='running' and lease_until<clock_timestamp()))
            order by case kind when 'email' then 0 when 'collect' then 1 when 'rank' then 2 when 'notify' then 3 else 4 end,run_after,id
            limit 1 for update skip locked)
            update jobs j set state='running',lease_owner=%s,lease_until=clock_timestamp()+%s*interval '1 second',attempts=attempts+1
            from candidate c where j.id=c.id returning j.*""", (owner, get_settings().worker_lease_seconds)).fetchone()
    return row


def finish(job, owner, result):
    with get_conn() as conn:
        conn.execute("""update jobs set state='succeeded',checkpoint=%s,finished_at=clock_timestamp(),lease_owner=null,lease_until=null,last_error=null
                     where id=%s and lease_owner=%s and state='running'""", (Jsonb(result), job["id"], owner))


def fail(job, owner, category, seconds=None):
    bounded_retry = job["attempts"] < 3
    state = "deferred" if seconds is not None else "pending" if bounded_retry else "failed"
    delay = seconds or min(21600, 60 * 2 ** min(job["attempts"], 8)) + random.randint(0, 30)
    # Invalid structured output gets at most three attempts before manual review.
    if category in ("invalid_output", "provider_error") and not bounded_retry:
        state = "failed"
    with get_conn() as conn:
        conn.execute("""update jobs set state=%s,last_error=%s,run_after=clock_timestamp()+%s*interval '1 second',lease_owner=null,lease_until=null
                     where id=%s and lease_owner=%s and state='running'""", (state, category, delay, job["id"], owner))


def rank_user(job):
    from app.recommendations import search_catalog
    user_id = job["payload"]["user_id"]
    try:
        result = search_catalog(user_id, job=job)
    finally:
        # Optional AI failure never rolls back deterministic catalog work.
        selected = select_matches(user_id)
    with get_conn() as conn:
        conn.execute("update users set last_ranked_version=%s where id=%s and context_version=%s", (result.get("context_version"),user_id,result.get("context_version")))
    return {"status": result["status"], "candidates":result.get("candidates_evaluated",0), **selected}


def handle(job):
    from app.summaries import summarize_job
    handlers = {"collect": lambda: collect_source(job["payload"]["source_id"]), "extract": lambda: extract_job(job),
                "rank": lambda: rank_user(job), "notify": lambda: select_matches(job["payload"]["user_id"]),
                "email": lambda: deliver_email(job["payload"]["outbox_id"]), "summary": lambda: summarize_job(job), "maintenance": lambda: {"ok": True}}
    return handlers[job["kind"]]()


def run_pass(stop=None):
    owner = uuid4()
    schedule_due()
    done = 0
    for _ in range(get_settings().worker_max_jobs):
        if stop and stop.is_set():
            break
        job = claim(owner)
        if not job:
            break
        heartbeat_stop = threading.Event()

        def renew():
            while not heartbeat_stop.wait(get_settings().worker_lease_seconds / 3):
                try:
                    with get_conn() as conn:
                        conn.execute("""update jobs set lease_until=clock_timestamp()+%s*interval '1 second'
                            where id=%s and lease_owner=%s and state='running'""", (get_settings().worker_lease_seconds, job["id"], owner))
                except Exception:
                    return  # expired leases can be recovered by another process

        heartbeat = threading.Thread(target=renew, daemon=True)
        heartbeat.start()
        try:
            result = handle(job)
            finish(job, owner, result)
            done += 1
        except (DeferredAI, EmailDeferred) as error:
            fail(job, owner, error.category, error.seconds)
        except FetchError as error:
            fail(job, owner, error.category, error.retry_after)
        except Exception as error:
            # No exception strings: DB/HTTP exceptions can include private inputs.
            fail(job, owner, type(error).__name__)
        finally:
            heartbeat_stop.set()
            heartbeat.join(timeout=1)
    with get_conn() as conn:
        conn.execute("update worker_heartbeats set last_success_at=clock_timestamp(),last_error=null where id='scheduler'")
    return {"completed_jobs": done, "worker_id": str(owner)}
