"""Unsubscribe and separately authorized sender OAuth, never student mailbox access."""
import secrets
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
import httpx
from psycopg.types.json import Jsonb

from app.accounts import consume_challenge, digest, issue_challenge
from app.auth import require_admin
from app.config import get_settings
from app.db import get_conn
from app.notifications import cipher, transport_status

router = APIRouter(prefix="/api", tags=["email"])
SEND_SCOPE = "https://www.googleapis.com/auth/gmail.send"


@router.get("/notifications/unsubscribe", response_class=HTMLResponse)
def unsubscribe_form(request: Request, token: str = "", lang: str = ""):
    # GET displays a confirmation; mail scanners must not silently change consent.
    if not token or len(token) > 200 or not token.isalnum():
        raise HTTPException(400, "ბმული არასწორია")
    with get_conn() as conn:
        user = conn.execute("select locale from users where unsubscribe_hash=%s", (digest(token),)).fetchone()
    locale = lang if lang in ("ka", "en") else user["locale"] if user else request.cookies.get("cc_locale", "ka")
    locale = "en" if locale == "en" else "ka"
    title = "Pause email notifications" if locale == "en" else "შეაჩერეთ ელფოსტის შეტყობინებები"
    detail = "Your account and saved opportunities will remain." if locale == "en" else "ანგარიში და შენახული შესაძლებლობები დარჩება."
    action = "Pause emails" if locale == "en" else "ელფოსტის შეჩერება"
    return HTMLResponse(f'''<!doctype html><html lang="{locale}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>CareerCards</title>
        <main><nav aria-label="Language"><a href="?token={token}&amp;lang=ka" lang="ka">ქართული</a> · <a href="?token={token}&amp;lang=en" lang="en">English</a></nav><h1>{title}</h1><p>{detail}</p>
        <form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="locale" value="{locale}"><button>{action}</button></form></main></html>''', headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})


@router.post("/notifications/unsubscribe", response_class=HTMLResponse)
async def unsubscribe(request: Request):
    # A bounded urlencoded body avoids adding multipart parsing just for this form.
    from urllib.parse import parse_qs
    raw = await request.body()
    if len(raw) > 512:
        raise HTTPException(400, "მოთხოვნა არასწორია")
    fields = parse_qs(raw.decode(errors="replace"))
    token = fields.get("token", [""])[0]
    with get_conn() as conn:
        user = conn.execute("""update users set notification_preferences=jsonb_set(notification_preferences,'{email}','false')
            where unsubscribe_hash=%s returning id,locale""", (digest(token),)).fetchone()
        if not user:
            raise HTTPException(400, "ბმული ვადაგასულია")
        conn.execute("update email_outbox set state='cancelled' where user_id=%s and purpose='match' and state='pending'", (user["id"],))
    locale = fields.get("locale", [user["locale"]])[0]
    locale = "en" if locale == "en" else "ka"
    title = "Emails paused" if locale == "en" else "ელფოსტა შეჩერებულია"
    detail = "You can enable emails again in your account settings." if locale == "en" else "ხელახლა ჩართვა ანგარიშის პარამეტრებიდან შეგიძლიათ."
    return HTMLResponse(f'<!doctype html><html lang="{locale}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CareerCards</title><main><h1>{title}</h1><p>{detail}</p></main></html>', headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})


@router.get("/admin/email", dependencies=[Depends(require_admin)])
def sender_status():
    return transport_status()


@router.post("/admin/email/test", dependencies=[Depends(require_admin)])
def test_email():
    settings = get_settings()
    if not settings.test_email_recipient:
        raise HTTPException(409, "Configure TEST_EMAIL_RECIPIENT first")
    if not transport_status()["configured"]:
        raise HTTPException(409, "Email transport is not configured")
    with get_conn() as conn:
        row = conn.execute("insert into email_outbox(purpose,dedupe_key) values ('test',%s) returning id", ("test:" + secrets.token_hex(16),)).fetchone()
    return {"id": row["id"], "status": "pending"}


@router.post("/admin/email/google/start", dependencies=[Depends(require_admin)])
def sender_start(response: Response):
    settings = get_settings()
    if not settings.google_client_id or not settings.google_client_secret or not settings.token_encryption_key:
        raise HTTPException(409, "Configure Google OAuth client and TOKEN_ENCRYPTION_KEY first")
    browser = secrets.token_urlsafe(32)
    with get_conn() as conn:
        state = issue_challenge(conn, None, "gmail_sender", {"browser": digest(browser)}, minutes=10)
    response.set_cookie("cc_sender", browser, max_age=600, httponly=True, secure=settings.app_env == "production", samesite="lax", path="/")
    return {"url": "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({"client_id": settings.google_client_id,
        "redirect_uri": settings.google_sender_redirect_uri, "response_type": "code", "scope": SEND_SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state})}


@router.get("/admin/email/google/callback")
def sender_callback(request: Request, state: str = "", code: str = ""):
    settings = get_settings()
    with get_conn() as conn:
        challenge = consume_challenge(conn, state, "gmail_sender")
    if not secrets.compare_digest(challenge["payload"].get("browser", ""), digest(request.cookies.get("cc_sender", ""))):
        raise HTTPException(400, "Sender OAuth session mismatch")
    try:
        with httpx.Client(timeout=20) as client:
            response = client.post("https://oauth2.googleapis.com/token", data={"code": code, "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret, "redirect_uri": settings.google_sender_redirect_uri, "grant_type": "authorization_code"})
            response.raise_for_status()
            token = response.json()
        if SEND_SCOPE not in token.get("scope", "").split() or not token.get("refresh_token"):
            raise ValueError()
        encrypted = cipher().encrypt(token["refresh_token"].encode()).decode()
    except Exception:
        raise HTTPException(502, "Sender connection failed; check scope/test user configuration and reconnect") from None
    with get_conn() as conn:
        conn.execute("""insert into provider_connections(id,encrypted_refresh_token,scopes) values ('gmail-sender',%s,%s)
            on conflict (id) do update set encrypted_refresh_token=excluded.encrypted_refresh_token,scopes=excluded.scopes,state='connected',updated_at=clock_timestamp()""", (encrypted, SEND_SCOPE))
    result = RedirectResponse(settings.frontend_url.rstrip("/") + "/admin?sender=connected", status_code=303)
    result.delete_cookie("cc_sender", path="/")
    return result


@router.post("/admin/email/google/disconnect", dependencies=[Depends(require_admin)])
def sender_disconnect():
    with get_conn() as conn:
        connection = conn.execute("select * from provider_connections where id='gmail-sender' for update").fetchone()
        if connection:
            try:
                refresh = cipher().decrypt(connection["encrypted_refresh_token"].encode()).decode()
                response = httpx.post("https://oauth2.googleapis.com/revoke", data={"token": refresh}, timeout=15)
                if response.status_code not in (200, 400):
                    raise ValueError()
            except Exception:
                raise HTTPException(502, "Provider revocation failed; retry or revoke in Google Account permissions") from None
            conn.execute("delete from provider_connections where id='gmail-sender'")
    return {"ok": True}
