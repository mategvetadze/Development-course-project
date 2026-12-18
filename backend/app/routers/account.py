"""Account API; all private resources derive their owner from the session cookie."""
import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Literal
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb
from pydantic import Field, ValidationError, model_validator

from app.accounts import (COOKIE, User, check_origin, consume_challenge, current_user, digest, issue_challenge,
                          normalize_email, password_hash, password_matches, public_account, rate_limit,
                          request_ranking, session)
from app.config import get_settings
from app.contracts import NotificationPreferences, Preferences, StrictModel
from app.db import get_conn

router = APIRouter(prefix="/api", tags=["accounts"])


class Credentials(StrictModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=10, max_length=128, repr=False)
    locale: Literal["ka", "en"] = "ka"
    password_confirmation: str | None = Field(default=None, min_length=10, max_length=128, repr=False)

    @model_validator(mode="after")
    def confirmed(self):
        if self.password_confirmation is not None and self.password_confirmation != self.password:
            raise ValueError("Password confirmation does not match")
        return self


class LocaleIn(StrictModel):
    locale: Literal["ka", "en"]


class EmailIn(StrictModel):
    email: str = Field(max_length=254)


class ChallengeIn(StrictModel):
    token: str = Field(min_length=20, max_length=200, repr=False)
    password: str | None = Field(default=None, min_length=10, max_length=128, repr=False)
    password_confirmation: str | None = Field(default=None, min_length=10, max_length=128, repr=False)

    @model_validator(mode="after")
    def confirmed(self):
        if self.password_confirmation is not None and self.password_confirmation != self.password:
            raise ValueError("Password confirmation does not match")
        return self


class ProfileIn(StrictModel):
    context_version: int = Field(ge=1)
    preferences: Preferences


class ConfirmIn(StrictModel):
    confirm: str


@router.get("/account/configuration")
def configuration():
    from app.notifications import transport_status
    settings = get_settings()
    with get_conn() as conn:
        heartbeat = conn.execute("select last_success_at from worker_heartbeats where id='scheduler'").fetchone()
    last = heartbeat["last_success_at"] if heartbeat else None
    recent = bool(last and last >= datetime.now(timezone.utc) - timedelta(seconds=max(900, settings.worker_scan_seconds * 3)))
    return {"google_login": bool(settings.google_client_id and settings.google_client_secret),
            "email": transport_status(), "google_scope": "openid email",
            "automation": {"recently_active": recent, "last_checked_at": last, "timezone": "Asia/Tbilisi", "daily_hour": 9,
                           "discovery_interval_seconds": settings.discovery_interval_seconds, "daily_time_configurable": True},
            "ai": bool(settings.google_api_key and settings.gemini_model and settings.gemini_free_tier_confirmed)}


@router.post("/account/register", dependencies=[Depends(check_origin)])
def register(body: Credentials, request: Request, response: Response):
    rate_limit(request, "register", limit=8)
    email = normalize_email(body.email)
    try:
        with get_conn() as conn:
            user = conn.execute("insert into users(email,password_hash,unsubscribe_hash,locale,notification_preferences) values (%s,%s,%s,%s,%s) returning *",
                                (email, password_hash(body.password), digest(secrets.token_urlsafe(40)), body.locale,
                                 Jsonb(NotificationPreferences(paused=True).model_dump()))).fetchone()
            session(conn, user["id"], response)
    except UniqueViolation:
        raise HTTPException(409, "ამ მისამართით ანგარიში უკვე არსებობს. სცადეთ შესვლა ან პაროლის აღდგენა") from None
    return public_account(user)


@router.post("/account/login", dependencies=[Depends(check_origin)])
def login(body: Credentials, request: Request, response: Response):
    rate_limit(request, "login")
    with get_conn() as conn:
        user = conn.execute("select * from users where email=%s", (normalize_email(body.email),)).fetchone()
        if not password_matches(body.password, user["password_hash"] if user else None):
            raise HTTPException(401, "ელფოსტა ან პაროლი არასწორია")
        session(conn, user["id"], response)
    return public_account(user)


@router.post("/account/logout", dependencies=[Depends(check_origin)])
def logout(request: Request, response: Response):
    with get_conn() as conn:
        conn.execute("delete from account_sessions where token_hash=%s", (digest(request.cookies.get(COOKIE, "")),))
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}


@router.get("/me")
def me(user: User, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return public_account(user)


@router.post("/me/locale")
def locale(body: LocaleIn, user: User):
    # Presentation preference does not invalidate a draft profile/context version.
    with get_conn() as conn:
        conn.execute("update users set locale=%s where id=%s", (body.locale, user["id"]))
    return {"locale": body.locale}


@router.post("/me/preferences")
def preferences(body: ProfileIn, user: User):
    with get_conn() as conn:
        current = conn.execute("select preferences from users where id=%s for update", (user["id"],)).fetchone()
        if not current:
            raise HTTPException(401, "Account no longer exists")
        try:
            merged = Preferences(**{**current["preferences"], **body.preferences.model_dump(exclude_unset=True)}).model_dump()
        except ValidationError:
            raise HTTPException(422, {"code":"conflicting_preference_fields","message":"Change a specific preference mode when clearing its value"}) from None
        updated = conn.execute("""update users set preferences=%s,context_version=context_version+1,onboarding_complete=true
             where id=%s and context_version=%s returning *""", (Jsonb(merged), user["id"], body.context_version)).fetchone()
        if not updated:
            raise HTTPException(409, "პროფილი სხვა ფანჯარაში შეიცვალა. განაახლეთ გვერდი")
        request_ranking(conn, user["id"], updated["context_version"])
    return public_account(updated)


@router.post("/me/reset-memory")
def reset_memory(user: User):
    with get_conn() as conn:
        updated = conn.execute("update users set inferred='[]',context_version=context_version+1 where id=%s returning *", (user["id"],)).fetchone()
        request_ranking(conn, user["id"], updated["context_version"])
    return public_account(updated)


@router.post("/me/reset-profile")
def reset_profile(body: ConfirmIn, user: User):
    if body.confirm != "RESET":
        raise HTTPException(400, "დასადასტურებლად ჩაწერეთ RESET")
    with get_conn() as conn:
        updated = conn.execute("update users set preferences='{}',inferred='[]',onboarding_complete=false,context_version=context_version+1 where id=%s returning *", (user["id"],)).fetchone()
        request_ranking(conn, user["id"], updated["context_version"])
    return public_account(updated)


@router.post("/me/notifications/preferences")
def notification_preferences(body: NotificationPreferences, user: User):
    from app.notifications import next_delivery
    if body.email and not user["email_verified"]:
        raise HTTPException(409, "ჯერ დაადასტურეთ ელფოსტა ან დაუკავშირეთ Google ანგარიში")
    with get_conn() as conn:
        current = conn.execute("select * from users where id=%s for update", (user["id"],)).fetchone()
        if not current:
            raise HTTPException(401, "Account no longer exists")
        previous = NotificationPreferences(**current["notification_preferences"])
        body = NotificationPreferences(**{**previous.model_dump(), **body.model_dump(exclude_unset=True)})
        if body.email and not current["email_verified"]:
            raise HTTPException(409, "Verify email first")
        updated = conn.execute("update users set notification_preferences=%s,context_version=context_version+1 where id=%s returning *", (Jsonb(body.model_dump()), user["id"])).fetchone()
        if body.paused or not (body.inbox or body.email):
            conn.execute("update notifications set cancelled_at=clock_timestamp() where user_id=%s and available_at>clock_timestamp() and cancelled_at is null", (user["id"],))
        elif any(getattr(previous, key) != getattr(body, key) for key in ("cadence", "daily_time", "timezone", "quiet_start", "quiet_end")):
            due = next_delivery(body)
            conn.execute("update notifications set available_at=%s where user_id=%s and available_at>clock_timestamp() and cancelled_at is null", (due, user["id"]))
            conn.execute("update email_outbox set next_attempt_at=%s where user_id=%s and purpose='match' and state='pending'", (due, user["id"]))
        if body.paused or not body.email:
            conn.execute("update email_outbox set state='cancelled' where user_id=%s and purpose='match' and state='pending'", (user["id"],))
        request_ranking(conn, user["id"], updated["context_version"])
    return {"ok": True, "preferences": body.model_dump(), "account": public_account(updated)}


@router.post("/me/delete")
def delete_account(body: ConfirmIn, user: User, response: Response):
    if body.confirm != "DELETE":
        raise HTTPException(400, "დასადასტურებლად ჩაწერეთ DELETE")
    with get_conn() as conn:
        # Same owner lock as CV mutations and AI cache writes, before sweeping
        # private data. A late model response cannot recreate an orphan cache.
        conn.execute("select id from users where id=%s for update", (user["id"],))
        conn.execute("delete from runtime_runs where user_id=%s", (user["id"],))
        conn.execute("delete from jobs where payload->>'user_id'=%s", (str(user["id"]),))
        conn.execute("delete from ai_cache where cache_key like %s", (f"rank:{user['id']}:%",))
        conn.execute("delete from ai_cache where cache_key like %s", (f"semantic:{user['id']}:%",))
        conn.execute("delete from users where id=%s", (user["id"],))
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True, "anonymous_course_records": "Independent anonymous course records are not relabeled by account creation"}


@router.post("/me/verify-email")
def request_verification(request: Request, user: User):
    from app.notifications import queue_account_mail, transport_status
    rate_limit(request, "verify-email", limit=5)
    if not transport_status()["configured"]:
        raise HTTPException(503, "ელფოსტის გამგზავნი ჯერ არ არის გამართული. შეგიძლიათ Google-ით შესვლა")
    with get_conn() as conn:
        token = issue_challenge(conn, user["id"], "verify_email")
        queue_account_mail(conn, user["id"], "verify_email", token)
    return {"queued": True, "status": "pending"}


@router.post("/account/verify-email", dependencies=[Depends(check_origin)])
def verify_email(body: ChallengeIn):
    with get_conn() as conn:
        challenge = consume_challenge(conn, body.token, "verify_email")
        conn.execute("update users set email_verified=true where id=%s", (challenge["user_id"],))
    return {"ok": True}


@router.post("/account/forgot-password", dependencies=[Depends(check_origin)])
def forgot_password(body: EmailIn, request: Request):
    from app.notifications import queue_account_mail, transport_status
    rate_limit(request, "password-reset", limit=5)
    if not transport_status()["configured"]:
        raise HTTPException(503, "პაროლის აღდგენის ელფოსტა ჯერ არ არის გამართული")
    with get_conn() as conn:
        user = conn.execute("select * from users where email=%s", (normalize_email(body.email),)).fetchone()
        if user:
            token = issue_challenge(conn, user["id"], "reset_password")
            queue_account_mail(conn, user["id"], "reset_password", token)
    return {"ok": True, "message": "If this account exists, a reset link has been queued"}


@router.post("/account/reset-password", dependencies=[Depends(check_origin)])
def reset_password(body: ChallengeIn, request: Request):
    rate_limit(request, "reset-confirm", limit=10)
    if not body.password:
        raise HTTPException(422, "შეიყვანეთ ახალი პაროლი")
    with get_conn() as conn:
        challenge = consume_challenge(conn, body.token, "reset_password")
        conn.execute("update users set password_hash=%s where id=%s", (password_hash(body.password), challenge["user_id"]))
        conn.execute("delete from account_sessions where user_id=%s", (challenge["user_id"],))
        conn.execute("delete from account_challenges where user_id=%s and purpose='reset_password'", (challenge["user_id"],))
    return {"ok": True}


@router.get("/account/google/start")
def google_start(request: Request):
    settings = get_settings()
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(503, "Google შესვლისთვის OAuth კონფიგურაცია აკლია")
    rate_limit(request, "google-start")
    browser = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(48)
    user = current_user(request)
    with get_conn() as conn:
        state = issue_challenge(conn, user["id"] if user else None, "google_login", {"browser": digest(browser), "verifier": verifier,
                                "locale": "en" if request.cookies.get("cc_locale") == "en" else "ka"}, minutes=10)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    response = RedirectResponse("https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
        "client_id": settings.google_client_id, "redirect_uri": settings.google_redirect_uri, "response_type": "code",
        "scope": "openid email", "state": state, "code_challenge": challenge, "code_challenge_method": "S256"}), status_code=303)
    response.set_cookie("cc_oauth", browser, max_age=600, httponly=True, secure=settings.app_env == "production", samesite="lax", path="/")
    return response


@router.get("/account/google/callback")
def google_callback(request: Request, state: str = "", code: str = ""):
    settings = get_settings()
    with get_conn() as conn:
        challenge = consume_challenge(conn, state, "google_login")
    if not secrets.compare_digest(challenge["payload"].get("browser", ""), digest(request.cookies.get("cc_oauth", ""))):
        raise HTTPException(400, "Google შესვლის სესია არ ემთხვევა")
    try:
        with httpx.Client(timeout=15) as client:
            token = client.post("https://oauth2.googleapis.com/token", data={"code": code, "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret, "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code", "code_verifier": challenge["payload"]["verifier"]})
            token.raise_for_status()
            info = client.get("https://openidconnect.googleapis.com/v1/userinfo", headers={"Authorization": "Bearer " + token.json()["access_token"]})
            info.raise_for_status()
            identity = info.json()
        if identity.get("email_verified") is not True or not identity.get("sub"):
            raise ValueError()
        email = normalize_email(identity["email"])
    except Exception:
        raise HTTPException(502, "Google ანგარიშის გადამოწმება ვერ დასრულდა. სცადეთ ხელახლა") from None
    response = RedirectResponse(settings.frontend_url.rstrip("/") + "/?account=connected", status_code=303)
    response.delete_cookie("cc_oauth", path="/")
    try:
        with get_conn() as conn:
            user = conn.execute("select * from users where google_sub=%s", (identity["sub"],)).fetchone()
            if challenge["user_id"]:
                linked = current_user(request)
                if not linked or linked["id"] != challenge["user_id"] or (user and user["id"] != linked["id"]):
                    raise HTTPException(409, "ჯერ შედით იმ ანგარიშში, რომლის დაკავშირებაც გსურთ")
                if linked["email"] != email:
                    raise HTTPException(409, "დაკავშირებისთვის Google-ისა და ანგარიშის ელფოსტა უნდა ემთხვეოდეს")
                user = conn.execute("update users set google_sub=%s,email_verified=true where id=%s returning *", (identity["sub"], linked["id"])).fetchone()
            elif not user:
                if conn.execute("select 1 from users where email=%s", (email,)).fetchone():
                    raise HTTPException(409, "ეს ელფოსტა უკვე გამოიყენება. ჯერ პაროლით შედით და შემდეგ დაუკავშირეთ Google")
                user = conn.execute("insert into users(email,email_verified,google_sub,unsubscribe_hash,locale,notification_preferences) values (%s,true,%s,%s,%s,%s) returning *",
                                    (email, identity["sub"], digest(secrets.token_urlsafe(40)), challenge["payload"].get("locale", "ka"),
                                     Jsonb(NotificationPreferences(paused=True).model_dump()))).fetchone()
            session(conn, user["id"], response)
    except UniqueViolation:
        raise HTTPException(409, "Google ანგარიში უკვე დაკავშირებულია") from None
    return response
