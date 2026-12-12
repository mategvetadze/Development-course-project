"""PostgreSQL durable queue. Leases recover crashes; handlers must be idempotent."""
from datetime import datetime, timezone
import random
import threading
from uuid import uuid4

from psycopg.types.json import Jsonb

from app.accounts import context
from app.ai import DeferredAI, extract_job, generate
from app.config import get_settings
from app.contracts import Opportunity, RankingExplanation
from app.db import get_conn
from app.matching import rank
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
        conn.execute("delete from account_sessions where expires_at<clock_timestamp()")
        conn.execute("delete from account_challenges where expires_at<clock_timestamp()")
        conn.execute("delete from auth_limits where window_start<clock_timestamp()-interval '1 day'")
        conn.execute("delete from ai_cache where role='ranking' and created_at<clock_timestamp()-interval '7 days'")
        conn.execute("""insert into worker_heartbeats(id,last_started_at,next_scan_at) values ('scheduler',clock_timestamp(),clock_timestamp()+%s*interval '1 second')
            on conflict (id) do update set last_started_at=excluded.last_started_at,next_scan_at=excluded.next_scan_at""", (settings.worker_scan_seconds,))


def claim(owner):
    with get_conn() as conn:
        row = conn.execute("""with candidate as (
            select id from jobs where ((state in ('pending','deferred') and run_after<=clock_timestamp())
               or (state='running' and lease_until<clock_timestamp()))
            order by case kind when 'email' then 0 when 'collect' then 1 when 'notify' then 2 when 'rank' then 3 else 4 end,run_after,id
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
    user_id = job["payload"]["user_id"]
    with get_conn() as conn:
        user = conn.execute("select * from users where id=%s", (user_id,)).fetchone()
        if not user:
            return {"status": "account_deleted"}
        snapshot = context(conn, user["id"])
        rows = conn.execute("""select * from opportunities where status='published' and
            (deadline is null or deadline >= (clock_timestamp() at time zone 'Asia/Tbilisi')::date) order by first_seen_at desc limit 2000""").fetchall()
    candidates = [(row, rank(Opportunity(**row["data"]), snapshot)) for row in rows]
    candidates = sorted((item for item in candidates if not item[1]["excluded"]), key=lambda item: (-item[1]["score"], str(item[0]["id"])))
    # Notifications never wait for an optional explanation model call.
    result = select_matches(user["id"])
    if snapshot.preferences.ai_personalization and candidates:
        row, match = candidates[0]
        generate("ranking", {"context": snapshot.model_dump(mode="json"), "opportunity_id": str(row["id"]),
            "opportunity": row["data"], "deterministic_match": match}, RankingExplanation,
            f"rank:{user['id']}:{snapshot.context_version}:{row['id']}:{row['revision']}",
            job_id=job["id"], opportunity_id=row["id"], user_id=user["id"], context_version=snapshot.context_version)
    with get_conn() as conn:
        conn.execute("update users set last_ranked_version=%s where id=%s and context_version=%s", (snapshot.context_version, user["id"], snapshot.context_version))
        conn.execute("insert into runtime_runs(job_id,user_id,context_version,role,status) values (%s,%s,%s,'ranking','deterministic_succeeded')", (job["id"], user["id"], snapshot.context_version))
    return {"status": "ranked", "candidates": len(candidates), **result}


def handle(job):
    handlers = {"collect": lambda: collect_source(job["payload"]["source_id"]), "extract": lambda: extract_job(job),
                "rank": lambda: rank_user(job), "notify": lambda: select_matches(job["payload"]["user_id"]),
                "email": lambda: deliver_email(job["payload"]["outbox_id"]), "maintenance": lambda: {"ok": True}}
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
