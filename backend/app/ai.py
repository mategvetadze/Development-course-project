"""Bounded Gemini calls; durable global budgets, tenant-aware cache and strict outputs."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import random
import re

from google import genai
from google.genai import types
from psycopg.types.json import Jsonb

from app.config import get_settings
from app.connectors import clean_text
from app.contracts import Opportunity, OpportunityEvidence, RankingExplanation
from app.db import get_conn

PROMPTS = Path(__file__).parent / "prompts"


class DeferredAI(Exception):
    def __init__(self, category, seconds=3600):
        self.category = category
        self.seconds = min(86400, max(30, seconds))
        super().__init__(category)


def prompt(role):
    manifest = json.loads((PROMPTS / "manifest.json").read_text(encoding="utf-8"))
    spec = manifest["roles"][role]
    return spec["version"], (PROMPTS / spec["file"]).read_text(encoding="utf-8")


def sanitize(value):
    if isinstance(value, dict):
        return {key: sanitize(item) for key, item in value.items() if key not in ("email", "phone", "access_token", "refresh_token")}
    if isinstance(value, list):
        return [sanitize(item) for item in value]
    if isinstance(value, str):
        return clean_text(value)
    return value


def generate(role, payload, output_type, cache_key, *, job_id=None, source_id=None, opportunity_id=None, user_id=None, context_version=None):
    settings = get_settings()
    version, instruction = prompt(role)
    if not settings.google_api_key or not settings.gemini_model or not settings.gemini_free_tier_confirmed:
        raise DeferredAI("ai_configuration_or_free_tier_unconfirmed", 21600)
    encoded = json.dumps(sanitize(payload), ensure_ascii=False, default=str)
    if len(encoded) > settings.ai_max_input_chars + 8000:
        raise DeferredAI("ai_input_limit", 86400)
    # Reserve a conservative UTF-8 byte upper bound plus bounded output. Failed
    # calls retain reservations, so errors cannot evade the project's budget.
    reserved = len((instruction + encoded).encode("utf-8")) + settings.ai_max_output_tokens
    key = cache_key + ":" + settings.gemini_model + ":" + version
    with get_conn() as conn:
        conn.autocommit = True
        cached = conn.execute("select result from ai_cache where cache_key=%s", (key,)).fetchone()
        if cached:
            return output_type.model_validate(cached["result"])
        locked = conn.execute("select pg_try_advisory_lock(hashtextextended('careercards:gemini',0)) as ok").fetchone()["ok"]
        if not locked:
            raise DeferredAI("ai_concurrency_limit", 60)
        try:
            with conn.transaction():
                conn.execute("insert into ai_usage(day) values (current_date) on conflict do nothing")
                usage = conn.execute("select * from ai_usage where day=current_date for update").fetchone()
                now = datetime.now(timezone.utc)
                if usage["blocked_until"] and usage["blocked_until"] > now:
                    raise DeferredAI("ai_provider_cooldown", int((usage["blocked_until"] - now).total_seconds()))
                if usage["requests"] >= settings.ai_daily_requests or usage["reserved_tokens"] + reserved > settings.ai_daily_tokens:
                    raise DeferredAI("ai_daily_budget", 3600)
                if usage["last_request_at"] and (now - usage["last_request_at"]).total_seconds() < 60 / settings.ai_requests_per_minute:
                    raise DeferredAI("ai_rate_limit", 60)
                conn.execute("update ai_usage set requests=requests+1,reserved_tokens=reserved_tokens+%s,last_request_at=clock_timestamp() where day=current_date", (reserved,))
            status, error_category, actual = "failed", None, 0
            try:
                if user_id:
                    current = conn.execute("select context_version from users where id=%s",(user_id,)).fetchone()
                    if not current or current["context_version"] != context_version:
                        raise ValueError("superseded_context")
                with genai.Client(api_key=settings.google_api_key,
                    http_options=types.HttpOptions(timeout=20000, retry_options=types.HttpRetryOptions(attempts=1))) as client:
                    result = client.models.generate_content(model=settings.gemini_model, contents=encoded,
                        config=types.GenerateContentConfig(system_instruction=instruction, response_mime_type="application/json",
                            response_json_schema=output_type.model_json_schema(), max_output_tokens=settings.ai_max_output_tokens, temperature=0))
                actual = int(getattr(result.usage_metadata, "total_token_count", 0) or 0)
                if not result.text or len(result.text) > 30000:
                    raise ValueError("bounded_output_missing")
                output = output_type.model_validate_json(result.text)
                if role == "extraction":
                    validate_extraction(output, payload)
                elif role == "ranking":
                    if str(output.opportunity_id) != str(opportunity_id):
                        raise ValueError("candidate_mismatch")
                    allowed = {fact.get("evidence_id") for fact in payload["opportunity"].get("facts", {}).values()}
                    if not set(output.evidence_ids).issubset(allowed):
                        raise ValueError("evidence_mismatch")
                elif role in ("summary", "semantic"):
                    validate_grounded(output, sanitize(payload), role, opportunity_id)
                with conn.transaction():
                    if user_id:
                        current = conn.execute("select context_version from users where id=%s for update", (user_id,)).fetchone()
                        if not current or current["context_version"] != context_version:
                            raise ValueError("superseded_context")
                    conn.execute("insert into ai_cache(cache_key,role,prompt_version,model,result) values (%s,%s,%s,%s,%s) on conflict do nothing",
                        (key, role, version, settings.gemini_model, Jsonb(output.model_dump(mode="json"))))
                conn.execute("update ai_usage set actual_tokens=actual_tokens+%s where day=current_date", (actual,))
                status = "succeeded"
                return output
            except Exception as error:
                code = getattr(error, "code", None)
                error_category = "quota_exhausted" if code == 429 else "provider_unavailable" if code in (500, 502, 503, 504) else "invalid_output" if isinstance(error, ValueError) else "provider_error"
                delay = 3600 if code == 429 else 300 + random.randint(0, 60)
                # Read Retry-After when exposed by the SDK without logging it.
                response = getattr(error, "response", None)
                retry = getattr(response, "headers", {}).get("Retry-After", "") if response is not None else ""
                if str(retry).isdigit():
                    delay = max(delay, min(86400, int(retry)))
                if code == 429:
                    conn.execute("update ai_usage set blocked_until=clock_timestamp()+%s*interval '1 second' where day=current_date", (delay,))
                raise DeferredAI(error_category, delay) from None
            finally:
                conn.execute("""insert into runtime_runs(job_id,source_id,opportunity_id,user_id,context_version,role,prompt_version,model,status,usage_tokens,error_category)
                    values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (job_id, source_id, opportunity_id if conn.execute("select 1 from opportunities where id=%s", (opportunity_id,)).fetchone() else None,
                     user_id if conn.execute("select 1 from users where id=%s", (user_id,)).fetchone() else None,
                     context_version, role, version, settings.gemini_model, status, actual, error_category))
        finally:
            conn.execute("select pg_advisory_unlock(hashtextextended('careercards:gemini',0))")


def text_values(value):
    if isinstance(value, dict):
        return [part for item in value.values() for part in text_values(item)]
    if isinstance(value, list):
        return [part for item in value for part in text_values(item)]
    return [str(value)] if value is not None else []


def validate_grounded(output, payload, role, opportunity_id):
    if str(output.opportunity_id) != str(opportunity_id):
        raise ValueError("candidate_mismatch")
    source = text_values(payload["opportunity"])
    statements = []
    if role == "summary":
        if output.language != payload["language"]:
            raise ValueError("language_mismatch")
        statements = ([output.overview] if output.overview else []) + [item for field in
            ("responsibilities", "requirements", "conditions", "benefits", "application") for item in getattr(output, field)]
        if not statements:
            raise ValueError("empty_summary")
        for missing in output.missing_information:
            field = "experience" if missing == "experience" else "city" if missing == "location" else missing
            known = payload["opportunity"].get(field)
            if missing in ("experience","salary"):
                known = known or payload["opportunity"].get("experience_years" if missing == "experience" else "salary_min_gel") is not None
            if known:
                raise ValueError("false_missing_information")
    else:
        statements = output.reasons + output.caveats
        context_text = text_values(payload["context"])
        if any(not any(quote in value for value in context_text) for quote in output.user_quotes):
            raise ValueError("ungrounded_user_claim")
        if output.fit in ("strong", "potential") and (not output.reasons or not output.user_quotes):
            raise ValueError("unsupported_positive_match")
    if any(not any(statement.quote in value for value in source) for statement in statements):
        raise ValueError("ungrounded_source_claim")


def validate_extraction(output, evidence):
    text = evidence["text"]
    try:
        document = json.loads(text)
        source_fields = document.get("source_fields", {})
        passages = [text, document.get("description", ""), *source_fields.values()]
    except (ValueError, AttributeError, TypeError):
        source_fields, passages = {}, [text]
    passages = [str(value) for value in passages]
    unsupported = []
    for field, value in output.model_dump(mode="json").items():
        if field in ("schema_version", "facts", "review_flags", "description") or value is None or value in ([], {}, "", "unknown"):
            continue
        fact = output.facts.get(field)
        if not fact or fact.evidence_id != evidence["evidence_id"] or not any(fact.quote in passage for passage in passages):
            unsupported.append(field)
            if field in ("title", "category"):
                # Core identity comes from the verified deterministic parser,
                # never a model guess. Unsupported optional claims abstain.
                if field not in source_fields:
                    raise ValueError("ungrounded_identity")
                setattr(output, field, source_fields[field])
            else:
                setattr(output, field, Opportunity.model_fields[field].get_default(call_default_factory=True))
            output.facts.pop(field, None)
    output.facts = {key: fact for key, fact in output.facts.items() if fact.evidence_id == evidence["evidence_id"] and any(fact.quote in passage for passage in passages)}
    output.review_flags = list(dict.fromkeys(output.review_flags + ["unsupported_" + field for field in unsupported]))[:29]
    if output.deadline and str(output.deadline.year) not in text:
        output.deadline = None
        output.deadline_precision = "unknown"
        output.review_flags.append("unsupported_deadline_year")
    if output.deadline_precision != "day":
        output.deadline = None
    elif not output.deadline:
        output.deadline_precision = "unknown"
    # A repaired draft still has to satisfy every cross-field canonical rule.
    Opportunity.model_validate(output.model_dump())


def extract_job(job):
    payload = job["payload"]
    with get_conn() as conn:
        evidence = conn.execute("select * from opportunity_evidence where id=%s and content_hash=%s", (payload["evidence_id"], payload["content_hash"])).fetchone()
        if not evidence:
            return {"status": "superseded"}
    contract = OpportunityEvidence(source_id=evidence["source_id"], external_id=evidence["external_id"], evidence_id=str(evidence["id"]),
        url=evidence["url"], fetched_at=evidence["fetched_at"], content_hash=evidence["content_hash"], text=evidence["text"][:get_settings().ai_max_input_chars])
    output = generate("extraction", contract.model_dump(mode="json"), Opportunity, "extract:" + contract.content_hash,
        job_id=job["id"], source_id=contract.source_id, opportunity_id=payload["opportunity_id"])
    output.review_flags = list(dict.fromkeys(output.review_flags + ["ai_draft_requires_curator_approval"]))[:30]
    with get_conn() as conn:
        conn.execute("""update opportunities set data=%s,category=%s,deadline=%s,published_date=%s,updated_at=clock_timestamp()
          where id=%s and content_hash=%s and authority<>'curator' and status='review'""",
          (Jsonb(output.model_dump(mode="json")), output.category, output.deadline, output.published_date, payload["opportunity_id"], payload["content_hash"]))
    return {"status": "review", "prompt_version": prompt("extraction")[0]}
