"""Consent-controlled inbox and durable email outbox. Acceptance is not delivery."""
import base64
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import hashlib
import hmac
import json
import secrets
import smtplib
import ssl
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from cryptography.fernet import Fernet
import httpx
from psycopg.types.json import Jsonb

from app.accounts import context, digest, normalize_email
from app.config import get_settings
from app.contracts import NotificationPreferences, Opportunity
from app.db import get_conn
from app.matching import rank
from app.safe_fetch import public_url

TBILISI = ZoneInfo("Asia/Tbilisi")


class EmailDeferred(Exception):
    def __init__(self, category, seconds=3600):
        self.category, self.seconds = category, seconds
        super().__init__(category)


def cipher():
    key = get_settings().token_encryption_key
    if not key:
        raise EmailDeferred("token_encryption_key_missing", 21600)
    try:
        return Fernet(key.encode())
    except ValueError:
        raise EmailDeferred("token_encryption_key_invalid", 21600) from None


def transport_status():
    settings = get_settings()
    required = ["TOKEN_ENCRYPTION_KEY"] if not settings.token_encryption_key else []
    if settings.email_transport == "smtp":
        for key in ("smtp_host", "smtp_username", "smtp_password", "email_from"):
            if not getattr(settings, key):
                required.append(key.upper())
    elif settings.email_transport == "gmail":
        for key in ("google_client_id", "google_client_secret", "email_from"):
            if not getattr(settings, key):
                required.append(key.upper())
        with get_conn() as conn:
            sender = conn.execute("select state from provider_connections where id='gmail-sender'").fetchone()
        if not sender or sender["state"] != "connected":
            required.append("GMAIL_SENDER_CONNECTION")
    else:
        required.append("EMAIL_TRANSPORT")
    return {"transport": settings.email_transport, "configured": not required, "missing": required,
            "delivery_evidence": "provider_acceptance_only"}


def queue_account_mail(conn, user_id, purpose, token):
    protected = cipher().encrypt(token.encode()).decode()
    conn.execute("insert into email_outbox(user_id,purpose,dedupe_key,payload) values (%s,%s,%s,%s)",
                 (user_id, purpose, f"{purpose}:{digest(token)}", Jsonb({"encrypted_token": protected})))


def quiet(now, prefs):
    hour = now.astimezone(TBILISI).hour
    start, end = prefs.quiet_start, prefs.quiet_end
    return False if start == end else start <= hour < end if start < end else hour >= start or hour < end


def next_delivery(prefs, now=None):
    now = (now or datetime.now(timezone.utc)).astimezone(TBILISI)
    target = now
    if prefs.cadence in ("daily", "digest"):
        target = now.replace(hour=9, minute=0, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        if prefs.cadence == "digest":
            target += timedelta(days=(7 - target.weekday()) % 7)
    if quiet(target, prefs):
        end = target.replace(hour=prefs.quiet_end, minute=0, second=0, microsecond=0)
        target = end if end > target else end + timedelta(days=1)
    return target.astimezone(timezone.utc)


def english_reason(value):
    """Translate deterministic match copy; source facts keep their original text."""
    labels = {"მიმართულება": "Field", "ქალაქი": "City", "სამუშაო ფორმატი": "Work format", "განრიგი": "Schedule",
              "გამოცდილება": "Experience", "მინიმალური ანაზღაურება": "Minimum salary", "ენა": "Language", "უნარები": "Skills"}
    for ka, en in labels.items():
        value = value.replace(ka + ":", en + ":")
    return value.replace("ემთხვევა თქვენს არჩევანს", "matches your preferences").replace(
        "ორგანიზაცია თქვენს სასურველ სიაშია", "An employer on your preferred list").replace(
        "თემა თქვენს ინტერესებს ემთხვევა", "The topic matches your interests").replace(
        "გათვალისწინებულია თქვენი წინა შეფასებები; მეხსიერების განულება შეგიძლიათ", "Your previous feedback is considered; you can reset it")


def select_matches(user_id):
    with get_conn() as conn:
        user = conn.execute("select * from users where id=%s for update", (user_id,)).fetchone()
        if not user:
            return {"selected": 0, "status": "account_deleted"}
        prefs = NotificationPreferences(**user["notification_preferences"])
        if prefs.paused or not (prefs.inbox or prefs.email):
            return {"selected": 0, "status": "paused"}
        if not user["onboarding_complete"]:
            return {"selected": 0, "status": "profile_incomplete"}
        snapshot = context(conn, user_id)
        used = conn.execute("select count(*) as n from notifications where user_id=%s and (created_at at time zone 'Asia/Tbilisi')::date=(clock_timestamp() at time zone 'Asia/Tbilisi')::date", (user_id,)).fetchone()["n"]
        rows = conn.execute("""select o.* from opportunities o where status='published'
             and (deadline is null or deadline >= (clock_timestamp() at time zone 'Asia/Tbilisi')::date)
             and not exists (select 1 from notifications n where n.user_id=%s and n.opportunity_id=o.id)
             and not exists (select 1 from user_opportunities u where u.user_id=%s and u.opportunity_id=o.id and u.dismissed)
             order by first_seen_at desc limit 2000""", (user_id, user_id)).fetchall()
        candidates = []
        for row in rows:
            data = Opportunity(**row["data"])
            score = rank(data, snapshot)
            if not score["excluded"] and score["eligibility"] == "eligible" and score["score"] >= prefs.threshold:
                candidates.append((row, data, score))
        candidates.sort(key=lambda item: (-item[2]["score"], str(item[0]["id"])))
        selected = 0
        for row, data, score in candidates[:max(0, prefs.max_per_day - used)]:
            body = " · ".join(score["reasons"][:2]) or "ემთხვევა თქვენს არჩეულ პირობებს"
            if user.get("locale") == "en":
                body = english_reason(body).replace("ემთხვევა თქვენს არჩეულ პირობებს", "Matches your saved preferences")
            due = next_delivery(prefs)
            notification = conn.execute("""insert into notifications(user_id,opportunity_id,title,body,score,available_at)
                values (%s,%s,%s,%s,%s,%s) on conflict do nothing returning id""", (user_id, row["id"], data.title, body, score["score"], due)).fetchone()
            if not notification:
                continue
            selected += 1
            if prefs.email and user["email_verified"]:
                conn.execute("""insert into email_outbox(user_id,notification_id,purpose,dedupe_key,next_attempt_at)
                   values (%s,%s,'match',%s,%s) on conflict do nothing""",
                   (user_id, notification["id"], f"match:{user_id}:{row['id']}:email", due))
        return {"selected": selected, "context_version": snapshot.context_version}


def gmail_send(message):
    settings = get_settings()
    with get_conn() as conn:
        sender = conn.execute("select * from provider_connections where id='gmail-sender' and state='connected'").fetchone()
    if not sender:
        raise EmailDeferred("gmail_reconnect_required", 21600)
    refresh = cipher().decrypt(sender["encrypted_refresh_token"].encode()).decode()
    with httpx.Client(timeout=20) as client:
        token = client.post("https://oauth2.googleapis.com/token", data={"client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret, "refresh_token": refresh, "grant_type": "refresh_token"})
        if token.status_code != 200:
            with get_conn() as conn:
                conn.execute("update provider_connections set state='reconnect_required' where id='gmail-sender'")
            raise EmailDeferred("gmail_reconnect_required", 21600)
        # No inbox read scope; Gmail accepts a MIME message using gmail.send only.
        response = client.post("https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            headers={"Authorization": "Bearer " + token.json()["access_token"]},
            json={"raw": base64.urlsafe_b64encode(message.as_bytes()).decode()})
        if response.status_code == 429:
            raise EmailDeferred("gmail_quota", 3600)
        response.raise_for_status()
        return response.json().get("id")


def _send(message):
    settings = get_settings()
    if settings.email_transport == "gmail":
        return gmail_send(message)
    if settings.email_transport != "smtp":
        raise EmailDeferred("email_not_configured", 21600)
    smtp_class = smtplib.SMTP_SSL if settings.smtp_ssl else smtplib.SMTP
    kwargs = {"context": ssl.create_default_context()} if settings.smtp_ssl else {}
    with smtp_class(settings.smtp_host, settings.smtp_port, timeout=20, **kwargs) as server:
        if not settings.smtp_ssl:
            server.starttls(context=ssl.create_default_context())
        server.login(settings.smtp_username, settings.smtp_password)
        refused = server.send_message(message)
        if refused:
            raise EmailDeferred("smtp_recipient_refused", 86400)
    return message["Message-ID"]


def deliver_email(outbox_id):
    settings = get_settings()
    if not transport_status()["configured"]:
        raise EmailDeferred("email_configuration_missing", 21600)
    with get_conn() as conn:
        conn.autocommit = True
        if not conn.execute("select pg_try_advisory_lock(hashtextextended('careercards:email',0)) as ok").fetchone()["ok"]:
            raise EmailDeferred("email_concurrency_limit", 60)
        try:
            with conn.transaction():
                outbox = conn.execute("select * from email_outbox where id=%s for update", (outbox_id,)).fetchone()
                if not outbox or outbox["state"] != "pending":
                    return {"status": outbox["state"] if outbox else "missing"}
                if outbox["next_attempt_at"] > datetime.now(timezone.utc):
                    # A preference change may move an already queued job later.
                    raise EmailDeferred("scheduled_delivery", max(1, int((outbox["next_attempt_at"] - datetime.now(timezone.utc)).total_seconds())))
                user = conn.execute("select * from users where id=%s for update", (outbox["user_id"],)).fetchone() if outbox["user_id"] else None
                if outbox["purpose"] != "test" and not user:
                    conn.execute("update email_outbox set state='cancelled' where id=%s", (outbox_id,))
                    return {"status": "cancelled"}
                today = conn.execute("select count(distinct provider_id) as n from email_outbox where accepted_at >= clock_timestamp()-interval '24 hours'").fetchone()["n"]
                if today >= settings.email_daily_limit:
                    raise EmailDeferred("project_email_daily_limit", 3600)
                message = EmailMessage()
                message["From"] = normalize_email(settings.email_from)
                recipient = settings.test_email_recipient if outbox["purpose"] == "test" else user["email"]
                message["To"] = normalize_email(recipient)
                message["Message-ID"] = f"<careercards-{outbox_id}@{settings.email_from.split('@')[-1]}>"
                ids = [outbox_id]
                if outbox["purpose"] == "match":
                    prefs = NotificationPreferences(**user["notification_preferences"])
                    if not user["email_verified"] or not prefs.email or prefs.paused:
                        conn.execute("update email_outbox set state='cancelled' where id=%s", (outbox_id,))
                        return {"status": "cancelled"}
                    if quiet(datetime.now(timezone.utc), prefs):
                        raise EmailDeferred("quiet_hours", 3600)
                    sent = conn.execute("select count(distinct provider_id) as n from email_outbox where user_id=%s and purpose='match' and accepted_at >= clock_timestamp()-interval '24 hours'", (user["id"],)).fetchone()["n"]
                    if sent >= (prefs.max_per_day if prefs.cadence == "instant" else 1):
                        raise EmailDeferred("user_frequency_limit", 3600)
                    batch = conn.execute("""select e.id as outbox_id,n.opportunity_id,n.title,n.body,o.* from email_outbox e
                        join notifications n on n.id=e.notification_id join opportunities o on o.id=n.opportunity_id
                        where e.user_id=%s and e.purpose='match' and e.state='pending' and e.next_attempt_at<=clock_timestamp()
                        order by e.created_at limit %s""", (user["id"], prefs.max_per_day)).fetchall()
                    snapshot = context(conn, user["id"])
                    valid = []
                    for item in batch:
                        score = rank(Opportunity(**item["data"]), snapshot)
                        dismissed = conn.execute("select dismissed from user_opportunities where user_id=%s and opportunity_id=%s", (user["id"], item["opportunity_id"])).fetchone()
                        if item["status"] != "published" or (item["deadline"] and item["deadline"] < datetime.now(TBILISI).date()) or score["excluded"] or score["eligibility"] != "eligible" or score["score"] < prefs.threshold or (dismissed and dismissed["dismissed"]):
                            conn.execute("update email_outbox set state='cancelled' where id=%s", (item["outbox_id"],))
                        else:
                            valid.append(item)
                    if not valid:
                        return {"status": "cancelled"}
                    ids = [item["outbox_id"] for item in valid]
                    unsubscribe = hmac.new(settings.token_encryption_key.encode(), str(user["id"]).encode(), hashlib.sha256).hexdigest()
                    conn.execute("update users set unsubscribe_hash=%s where id=%s", (digest(unsubscribe), user["id"]))
                    unsubscribe_url = settings.public_api_url.rstrip("/") + "/api/notifications/unsubscribe?" + urlencode({"token": unsubscribe})
                    en = user.get("locale") == "en"
                    lines = ["CareerCards: new matching opportunities" if en else "CareerCards: ახალი შესაბამისი შესაძლებლობები", ""]
                    for item in valid:
                        lines.extend([item["title"], english_reason(item["body"]) if en else item["body"], public_url(item["canonical_url"]), ""])
                    lines.extend(["Opening the original listing does not submit an application." if en else "ორიგინალის გახსნა განაცხადის გაგზავნას არ ნიშნავს.",
                                  ("Stop email notifications: " if en else "ელფოსტის შეჩერება: ") + unsubscribe_url])
                    message["Subject"] = "CareerCards · New opportunities" if en else "CareerCards · ახალი შესაძლებლობები"
                    message["List-Unsubscribe"] = "<" + unsubscribe_url + ">"
                    message.set_content("\n".join(lines))
                elif outbox["purpose"] in ("verify_email", "reset_password"):
                    token = cipher().decrypt(outbox["payload"]["encrypted_token"].encode()).decode()
                    link = settings.frontend_url.rstrip("/") + "/?" + urlencode({"action": outbox["purpose"], "token": token})
                    en = user.get("locale") == "en"
                    message["Subject"] = ("CareerCards · Verify your email" if outbox["purpose"] == "verify_email" else "CareerCards · Reset your password") if en else ("CareerCards · ანგარიშის დადასტურება" if outbox["purpose"] == "verify_email" else "CareerCards · პაროლის აღდგენა")
                    message.set_content(("You requested an account action. This link expires in 30 minutes:\n" if en else "თქვენ მოითხოვეთ ანგარიშის მოქმედება. ბმული მოქმედებს 30 წუთი:\n") + link + ("\nIf you did not make this request, ignore this email." if en else "\nთუ მოთხოვნა თქვენ არ გამოგიგზავნიათ, უგულებელყავით ეს წერილი."))
                else:
                    if not settings.test_email_recipient:
                        raise EmailDeferred("test_recipient_missing", 21600)
                    message["Subject"] = "CareerCards · transport test"
                    message.set_content("This is the explicitly configured CareerCards test. Provider acceptance is not confirmed delivery.")
                conn.execute("update email_outbox set state='sending',sending_started_at=clock_timestamp(),attempts=attempts+1 where id=any(%s)", (ids,))
            # 'sending' commits BEFORE contacting the transport. A crash or an
            # ambiguous network error becomes uncertain, never blindly resent.
            try:
                provider_id = _send(message)
            except EmailDeferred as error:
                conn.execute("update email_outbox set state='pending',last_error=%s,next_attempt_at=clock_timestamp()+%s*interval '1 second' where id=any(%s)", (error.category, error.seconds, ids))
                raise
            except smtplib.SMTPAuthenticationError:
                conn.execute("update email_outbox set state='failed',last_error='sender_authentication_failed' where id=any(%s)", (ids,))
                raise EmailDeferred("sender_authentication_failed", 21600) from None
            except Exception:
                conn.execute("update email_outbox set state='uncertain',last_error='transport_acceptance_unknown' where id=any(%s)", (ids,))
                return {"status": "uncertain"}
            conn.execute("update email_outbox set state='accepted',provider_id=%s,accepted_at=clock_timestamp(),payload='{}',last_error=null where id=any(%s)", (provider_id, ids))
            return {"status": "accepted", "count": len(ids)}
        finally:
            conn.execute("select pg_advisory_unlock(hashtextextended('careercards:email',0))")
