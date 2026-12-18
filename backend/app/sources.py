"""Verified registry and idempotent evidence ingestion. Unknown facts stay reviewable."""
from datetime import datetime, timezone
import hashlib
import json
from urllib.parse import urlencode, urlsplit

from psycopg.types.json import Jsonb

from app.config import get_settings
from app.connectors import PARSING_VERSION, Listing, clean_text, collect
from app.contracts import Opportunity
from app.db import get_conn
from app.safe_fetch import FetchError, public_url, permitted_fetch


REGISTRY = [
    dict(id="jobs-ge", name="jobs.ge", url="https://jobs.ge/en/", official_url="https://jobs.ge/", connector="jobs", categories=["job", "internship"], allowed_hosts=["jobs.ge", "www.jobs.ge"], enabled=True),
    dict(id="hr-ge", name="HR.ge", url="https://www.hr.ge/", official_url="https://www.hr.ge/", connector="hr", categories=["job", "internship"], allowed_hosts=["www.hr.ge", "hr.ge"], enabled=True),
    dict(id="tbc-careers", name="თიბისი", url="https://tbcbank.ge/ka/tbc/career", official_url="https://tbcbank.ge/ka/tbc/career", connector="tbc", categories=["job", "internship"], allowed_hosts=["tbcbank.ge", "www.tbcbank.ge", "api.smartrecruiters.com", "jobs.smartrecruiters.com", "careers.smartrecruiters.com"], enabled=True),
    dict(id="bog-careers", name="საქართველოს ბანკი", url="https://bankofgeorgia.ge/ka/about/career/vacancies", official_url="https://bankofgeorgia.ge/ka/about/career/vacancies", connector="bog", categories=["job", "internship"], allowed_hosts=["bankofgeorgia.ge", "jsc-bank-of-georgia.hirehive.com"], enabled=True),
    dict(id="btu-hackathons", name="BTU", url="https://btu.edu.ge/wp-json/wp/v2/posts?" + urlencode({"search": "ჰაკათონი"}), official_url="https://btu.edu.ge/", connector="wordpress", categories=["hackathon"], allowed_hosts=["btu.edu.ge", "www.btu.edu.ge"], enabled=True),
    dict(id="btu-courses", name="BTU", url="https://btu.edu.ge/wp-json/wp/v2/posts?" + urlencode({"search": "კურსი"}), official_url="https://btu.edu.ge/", connector="wordpress", categories=["course"], allowed_hosts=["btu.edu.ge", "www.btu.edu.ge"], enabled=True),
    dict(id="linkedin-import", name="LinkedIn · ბმულით/ტექსტით იმპორტი", url="https://www.linkedin.com/jobs/", official_url="https://www.linkedin.com/", connector="manual", categories=["job", "internship"], allowed_hosts=["www.linkedin.com", "linkedin.com"], enabled=False),
]


def seed_registry(conn):
    for source in REGISTRY:
        conn.execute("""insert into sources(id,name,url,official_url,connector,categories,allowed_hosts,enabled,status,interval_seconds,use_default_interval)
            values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,true) on conflict (id) do nothing""",
            (source["id"], source["name"], source["url"], source["official_url"], source["connector"], Jsonb(source["categories"]),
             Jsonb(source["allowed_hosts"]), source["enabled"], "unchecked" if source["enabled"] else "disabled",get_settings().discovery_interval_seconds))


def content_hash(listing):
    return hashlib.sha256(json.dumps({"text": listing.text, "facts": listing.data.model_dump(mode="json")}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def ingest(conn, source, listing: Listing):
    url = public_url(listing.url, source["allowed_hosts"])
    canonical = public_url(listing.canonical_url) if listing.canonical_url else url
    conn.execute("select pg_advisory_xact_lock(hashtextextended(%s,0))", ("ingest:"+canonical,))
    digest = content_hash(listing)
    # Only exact canonical URLs merge automatically. Similar titles/locations
    # require curator review; distinct branches are never collapsed by title.
    existing = conn.execute("select * from opportunities where canonical_url=%s for update", (canonical,)).fetchone()
    if not existing:
        existing = conn.execute("""select o.* from opportunities o join opportunity_evidence e on e.opportunity_id=o.id
            where e.source_id=%s and e.external_id=%s for update of o""", (source["id"],listing.external_id)).fetchone()
    now_date = datetime.now(timezone.utc).astimezone(__import__('zoneinfo').ZoneInfo("Asia/Tbilisi")).date()
    expired = listing.data.deadline is not None and listing.data.deadline < now_date
    authority = "structured_source" if listing.structured else "review"
    # AI/HTML is always a draft. Deterministic structured facts may publish only
    # after category and actionable-date checks; curated five-card sets stay manual.
    can_publish = listing.structured and not listing.data.review_flags and listing.data.deadline is not None
    status = "expired" if expired else "published" if can_publish else "review"
    data = listing.data.model_dump(mode="json")
    changed = not existing or existing["content_hash"] != digest
    prefer_existing = bool(existing and source["connector"] in ("jobs", "hr") and conn.execute("""select 1 from opportunity_evidence e
        join sources s on s.id=e.source_id where e.opportunity_id=%s and s.connector in ('bog','tbc') limit 1""", (existing["id"],)).fetchone())
    if existing:
        if changed and not prefer_existing:
            # A changed reviewed listing returns to review; curator corrections
            # are never silently replaced by a later scrape.
            if existing["authority"] == "curator":
                status, data, authority = "review", existing["data"], "curator"
            conn.execute("""update opportunities set data=%s,content_hash=%s,category=%s,status=%s,authority=%s,
                deadline=%s,published_date=%s,last_seen_at=clock_timestamp(),updated_at=clock_timestamp(),revision=revision+1 where id=%s""",
                (Jsonb(data), digest, listing.data.category, status, authority, data.get("deadline"), data.get("published_date"), existing["id"]))
        else:
            conn.execute("update opportunities set last_seen_at=clock_timestamp() where id=%s", (existing["id"],))
        opportunity_id = existing["id"]
    else:
        opportunity_id = conn.execute("""insert into opportunities(canonical_url,category,data,content_hash,status,authority,deadline,published_date)
            values (%s,%s,%s,%s,%s,%s,%s,%s) returning id""", (canonical, listing.data.category, Jsonb(data), digest, status, authority,
            listing.data.deadline, listing.data.published_date)).fetchone()["id"]
    # Minimal sanitized evidence projection; contact fields never enter AI input.
    evidence_text = json.dumps({"source_fields": {key: fact.value for key, fact in listing.data.facts.items()}, "description": clean_text(listing.text)}, ensure_ascii=False)[:20000]
    evidence = conn.execute("""insert into opportunity_evidence(opportunity_id,source_id,external_id,url,content_hash,text,parsing_version)
        values (%s,%s,%s,%s,%s,%s,%s) on conflict (source_id,external_id) do update set
        opportunity_id=excluded.opportunity_id,url=excluded.url,content_hash=excluded.content_hash,text=excluded.text,
        parsing_version=excluded.parsing_version,fetched_at=clock_timestamp(),last_seen_at=clock_timestamp() returning id""",
        (opportunity_id, source["id"], listing.external_id, url, digest, evidence_text, PARSING_VERSION)).fetchone()
    conn.execute("update opportunity_evidence set availability='reachable',availability_checked_at=clock_timestamp() where id=%s", (evidence["id"],))
    if changed and not prefer_existing and status == "review" and authority != "curator":
        conn.execute("insert into jobs(kind,dedupe_key,payload) values ('extract',%s,%s) on conflict do nothing",
            (f"extract:{opportunity_id}:{digest}", Jsonb({"opportunity_id": str(opportunity_id), "evidence_id": str(evidence["id"]), "content_hash": digest})))
    return opportunity_id, changed


def recheck_known(source):
    """Bounded rotating availability checks; never infer removal from index absence."""
    with get_conn() as conn:
        rows = conn.execute("""select e.id,e.opportunity_id,e.url from opportunity_evidence e join opportunities o on o.id=e.opportunity_id
            where e.source_id=%s and o.status='published' and e.last_seen_at<clock_timestamp()-%s*interval '1 second'
            and (e.availability_checked_at is null or e.availability_checked_at<clock_timestamp()-%s*interval '1 second')
            order by e.availability_checked_at nulls first,e.id limit %s""", (source["id"],source["interval_seconds"]*2,
            source["interval_seconds"],get_settings().source_max_listings)).fetchall()
    removed = 0
    for row in rows:
        try:
            permitted_fetch(row["url"],source["allowed_hosts"])
            status = "reachable"
        except FetchError as error:
            status = "unavailable" if error.category in ("http_404","http_410") else "unknown"
        with get_conn() as conn:
            conn.execute("update opportunity_evidence set availability=%s,availability_checked_at=clock_timestamp() where id=%s",(status,row["id"]))
            if status == "unavailable":
                changed = conn.execute("""update opportunities o set status='review',revision=revision+1,updated_at=clock_timestamp(),
                    data=jsonb_set(data,'{review_flags}',jsonb_path_query_array(data,'$.review_flags[0 to 28]')||'["source_unavailable"]'::jsonb)
                    where id=%s and status='published' and not exists(select 1 from opportunity_evidence e
                        where e.opportunity_id=o.id and e.id<>%s and e.availability='reachable'
                        and e.availability_checked_at>clock_timestamp()-interval '1 day') returning id""",(row["opportunity_id"],row["id"])).fetchone()
                removed += int(bool(changed))
    return removed


def collect_source(source_id):
    with get_conn() as conn:
        source = conn.execute("select * from sources where id=%s", (source_id,)).fetchone()
        if not source or not source["enabled"]:
            return {"status": "disabled", "count": 0}
        conn.execute("update sources set last_attempt_at=clock_timestamp() where id=%s", (source_id,))
    try:
        listings, cursor, response, complete = collect(source, get_settings().source_max_listings)
        with get_conn() as conn:
            changed, failures = 0, 0
            for listing in listings:
                try:
                    with conn.transaction():
                        changed += int(ingest(conn,source,listing)[1])
                except (ValueError, FetchError):
                    failures += 1
            complete = complete and failures == 0
            conn.execute("""update sources set last_success_at=clock_timestamp(),last_error=null,failures=0,status=%s,
                cursor=%s,etag=%s,last_modified=%s,fetched_count=%s,next_fetch_at=clock_timestamp()+interval_seconds*interval '1 second' where id=%s""",
                ("ok" if complete else "partial", Jsonb(cursor), response.etag, response.modified, len(listings), source_id))
            if changed:
                # Queue matching in this same worker pass, without waiting for a
                # future scheduler invocation to notice the catalog watermark.
                watermark = conn.execute("select max(updated_at) as stamp from opportunities where status='published'").fetchone()["stamp"]
                for user in conn.execute("select id,context_version from users where onboarding_complete").fetchall():
                    conn.execute("insert into jobs(kind,dedupe_key,payload) values ('rank',%s,%s) on conflict do nothing",
                        (f"rank:{user['id']}:{user['context_version']}:{watermark}",Jsonb({"user_id":str(user["id"]),"context_version":user["context_version"]})))
        removed = recheck_known(source)
        return {"status": "ok" if complete else "partial", "count": len(listings)-failures, "changed": changed,"invalid_listings":failures,"unavailable":removed}
    except FetchError as error:
        with get_conn() as conn:
            status = "blocked" if error.category in ("blocked", "robots_disallowed") else "unsupported" if "unsupported" in error.category else "error"
            conn.execute("""update sources set status=%s,last_error=%s,failures=failures+1,
                next_fetch_at=clock_timestamp()+greatest(%s,least(86400,3600*power(2,least(failures,4))))*interval '1 second' where id=%s""",
                (status, error.category, error.retry_after, source_id))
        raise
    except Exception:
        with get_conn() as conn:
            conn.execute("""update sources set status='error',last_error='collection_processing_failed',failures=failures+1,
                next_fetch_at=clock_timestamp()+interval '1 hour' where id=%s""",(source_id,))
        raise
