"""Private account/session helpers. Callers never authorize using a submitted user ID."""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import re
import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response
from psycopg.types.json import Jsonb

from app.config import get_settings
from app.contracts import NotificationPreferences, Preferences, UserPreferenceContext
from app.db import get_conn

COOKIE = "cc_session"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def password_hash(password):
    salt = secrets.token_hex(16)
    key = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return f"scrypt${salt}${key.hex()}"


def password_matches(password, stored):
    # Same expensive work for nonexistent accounts, to reduce timing disclosure.
    stored = stored or "scrypt$00000000000000000000000000000000$" + "00" * 64
    try:
        _, salt, expected = stored.split("$")
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
        return hmac.compare_digest(actual.hex(), expected)
    except (ValueError, TypeError):
        return False


def normalize_email(value):
    value = value.strip().lower()
    if len(value) > 254 or not re.fullmatch(r"[^\s@<>\r\n]+@[^\s@<>\r\n]+\.[^\s@<>\r\n]+", value):
        raise HTTPException(422, "შეიყვანეთ ელფოსტის სწორი მისამართი")
    return value


def rate_limit(request, operation, *, limit=20):
    # Only a one-way keyed hash is retained. Never trust forwarded IP headers.
    ip = request.client.host if request.client else "unknown"
    key = hmac.new(get_settings().admin_token.encode() or b"local-only", f"{operation}:{ip}".encode(), hashlib.sha256).hexdigest()
    with get_conn() as conn:
        row = conn.execute("""insert into auth_limits(key_hash) values (%s) on conflict (key_hash) do update set
            attempts=case when auth_limits.window_start < clock_timestamp()-interval '1 hour' then 1 else auth_limits.attempts+1 end,
            window_start=case when auth_limits.window_start < clock_timestamp()-interval '1 hour' then clock_timestamp() else auth_limits.window_start end
            returning attempts""", (key,)).fetchone()
    if row["attempts"] > limit:
        raise HTTPException(429, "მოთხოვნების ლიმიტი ამოიწურა. სცადეთ მოგვიანებით", headers={"Retry-After": "3600"})


def check_origin(request: Request):
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    allowed = set(get_settings().cors_origin_list + [get_settings().frontend_url.rstrip("/"), get_settings().public_api_url.rstrip("/")])
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") not in allowed:
        raise HTTPException(403, "მოთხოვნის წყარო დაუშვებელია")
    if request.cookies.get(COOKIE) and not origin and request.headers.get("X-Requested-With") != "CareerCards":
        raise HTTPException(403, "საჭიროა დაცული მოთხოვნა")


def current_user(request: Request):
    token = request.cookies.get(COOKIE, "")
    if not token or len(token) > 200:
        return None
    with get_conn() as conn:
        return conn.execute("""select u.* from account_sessions s join users u on u.id=s.user_id
            where s.token_hash=%s and s.expires_at>clock_timestamp()""", (digest(token),)).fetchone()


def require_user(request: Request):
    check_origin(request)
    user = current_user(request)
    if not user:
        raise HTTPException(401, "გასაგრძელებლად შედით ანგარიშში")
    return user


User = Annotated[dict, Depends(require_user)]
OptionalUser = Annotated[dict | None, Depends(current_user)]


def session(conn, user_id, response: Response):
    token = secrets.token_urlsafe(40)
    settings = get_settings()
    conn.execute("insert into account_sessions(token_hash,user_id,expires_at) values (%s,%s,%s)",
                 (digest(token), user_id, datetime.now(timezone.utc) + timedelta(days=settings.session_days)))
    response.set_cookie(COOKIE, token, httponly=True, secure=settings.app_env == "production",
                        samesite="lax", max_age=settings.session_days * 86400, path="/")
    response.headers["Cache-Control"] = "no-store"


def public_account(user):
    return {"id": str(user["id"]), "email": user["email"], "email_verified": user["email_verified"],
            "locale": user.get("locale", "ka"),
            "google_connected": bool(user["google_sub"]), "onboarding_complete": user["onboarding_complete"],
            "context_version": user["context_version"], "preferences": Preferences(**user["preferences"]).model_dump(),
            "inferred": user["inferred"], "notification_preferences": NotificationPreferences(**user["notification_preferences"]).model_dump()}


def context(conn, user_id):
    user = conn.execute("select * from users where id=%s", (user_id,)).fetchone()
    if not user:
        raise HTTPException(401, "ანგარიში აღარ არსებობს")
    recent = conn.execute("select opportunity_id from notifications where user_id=%s order by created_at desc limit 30", (user_id,)).fetchall()
    from app.cv import decrypt_text
    document = conn.execute("select * from cv_documents where user_id=%s", (user_id,)).fetchone()
    feedback = conn.execute("""select action,reason,notes,vacancy_context,occurred_at from feedback_events
        where user_id=%s order by occurred_at desc limit 20""", (user_id,)).fetchall()
    saved = conn.execute("""select o.id,o.data->>'title' as title from user_opportunities u join opportunities o on o.id=u.opportunity_id
        where u.user_id=%s and u.saved order by u.updated_at desc limit 10""", (user_id,)).fetchall()
    return UserPreferenceContext(user_id=user_id, context_version=user["context_version"], preferences=Preferences(**user["preferences"]),
        inferred=user["inferred"], recent_notification_ids=[r["opportunity_id"] for r in recent],
        cv_facts=document["professional_facts"] if document and document["status"] == "ready" else {},
        cv_text=decrypt_text(document), recent_feedback=feedback, saved_opportunities=saved)


def issue_challenge(conn, user_id, purpose, payload=None, minutes=30):
    token = secrets.token_urlsafe(40)
    conn.execute("insert into account_challenges(token_hash,user_id,purpose,payload,expires_at) values (%s,%s,%s,%s,%s)",
                 (digest(token), user_id, purpose, Jsonb(payload or {}), datetime.now(timezone.utc) + timedelta(minutes=minutes)))
    return token


def consume_challenge(conn, token, purpose):
    row = conn.execute("delete from account_challenges where token_hash=%s and purpose=%s and expires_at>clock_timestamp() returning *",
                       (digest(token), purpose)).fetchone()
    if not row:
        raise HTTPException(400, "ბმული ვადაგასულია ან უკვე გამოყენებულია")
    return row


def request_ranking(conn, user_id, version):
    conn.execute("""insert into jobs(kind,dedupe_key,payload) values ('rank',%s,%s)
                    on conflict (dedupe_key) do nothing""",
                 (f"rank:{user_id}:{version}", Jsonb({"user_id": str(user_id), "context_version": version})))
