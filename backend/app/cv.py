"""Private CV processing; originals discarded, extracted text encrypted at rest."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4

from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException
from psycopg.types.json import Jsonb

from app.accounts import request_ranking
from app.config import get_settings
from app.connectors import clean_text
from app.db import get_conn

PDF = "application/pdf"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
KNOWN_SKILLS = ("python", "javascript", "typescript", "java", "sql", "excel", "react", "node.js", "c++", "c#", "figma", "photoshop", "power bi", "html", "css", "accounting", "ბუღალტერია")


def encryption():
    try:
        return Fernet(get_settings().token_encryption_key.encode())
    except (ValueError, TypeError):
        raise HTTPException(503, {"code": "cv_encryption_not_configured"}) from None


def decrypt_text(row):
    if not row or row["status"] != "ready" or not row["encrypted_text"]:
        return ""
    try:
        return encryption().decrypt(row["encrypted_text"].encode()).decode()
    except InvalidToken:
        raise HTTPException(503, {"code": "cv_encryption_key_unavailable"}) from None


def metadata(row):
    if not row:
        return {"status": "absent"}
    return {key: str(row[key]) if key == "id" else row[key] for key in
            ("id", "media_type", "byte_size", "status", "professional_facts", "error_category", "uploaded_at", "processed_at")}


def local_facts(text):
    # These are literal mentions, never assertions about skill level/years.
    lower = text.casefold()
    skills = [skill for skill in KNOWN_SKILLS if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", lower)]
    languages = [name for name, pattern in (("English", r"english|ინგლისურ"), ("Georgian", r"georgian|ქართულ"), ("Russian", r"russian|რუსულ")) if re.search(pattern, lower)]
    return {"skill_mentions": skills, "language_mentions": languages, "extraction": "literal_mentions_only", "text_characters": len(text)}


def invalidate_private(conn, user_id):
    conn.execute("delete from ai_cache where cache_key like %s or cache_key like %s", (f"rank:{user_id}:%", f"semantic:{user_id}:%"))
    conn.execute("delete from recommendation_results where user_id=%s", (user_id,))


def process_upload(user_id, raw, media_type):
    settings = get_settings()
    crypt = encryption()
    if media_type not in (PDF, DOCX):
        raise HTTPException(415, {"code": "cv_type_not_supported"})
    kind = "pdf" if media_type == PDF else "docx"
    if not raw or (kind == "pdf" and not raw.startswith(b"%PDF-")) or (kind == "docx" and not raw.startswith(b"PK\x03\x04")):
        raise HTTPException(422, {"code": "cv_signature_mismatch"})
    fingerprint, document_id = hashlib.sha256(raw).hexdigest(), uuid4()
    with get_conn() as lease:
        lease.autocommit = True
        if not lease.execute("select pg_try_advisory_lock(hashtextextended('careercards:cv-parser',0)) as ok").fetchone()["ok"]:
            raise HTTPException(429, {"code": "cv_parser_busy"}, headers={"Retry-After": "20"})
        try:
            with lease.transaction():
                user = lease.execute("select * from users where id=%s for update", (user_id,)).fetchone()
                if not user:
                    raise HTTPException(401, "Account no longer exists")
                old = lease.execute("select * from cv_documents where user_id=%s", (user_id,)).fetchone()
                if old and old["content_hash"] == fingerprint and old["status"] == "ready":
                    return {**metadata(old), "reused": True, "context_version": user["context_version"]}
                lease.execute("""insert into cv_documents(user_id,id,content_hash,media_type,byte_size,status)
                    values (%s,%s,%s,%s,%s,'processing') on conflict (user_id) do update set
                    id=excluded.id,content_hash=excluded.content_hash,media_type=excluded.media_type,byte_size=excluded.byte_size,
                    status='processing',encrypted_text=null,professional_facts='{}',error_category=null,uploaded_at=clock_timestamp(),processed_at=null""",
                    (user_id, document_id, fingerprint, media_type, len(raw)))
                invalidate_private(lease, user_id)
                lease.execute("update users set context_version=context_version+1 where id=%s", (user_id,))
            # Fixed executable and script, no shell, filenames, disk, or inherited stdin.
            try:
                child = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("document_parser.py")), kind],
                    input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=settings.cv_parse_timeout_seconds,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
                result = json.loads(child.stdout) if child.returncode == 0 and len(child.stdout) <= 200000 else {"error": "document_parse_failed"}
            except subprocess.TimeoutExpired:
                result = {"error": "document_processing_timeout"}
            except (ValueError, OSError):
                result = {"error": "document_parse_failed"}
            text = result.get("text", "")
            with lease.transaction():
                user = lease.execute("select id from users where id=%s for update", (user_id,)).fetchone()
                if not user:
                    return {"status": "account_deleted"}
                row = lease.execute("""update cv_documents set status=%s,encrypted_text=%s,professional_facts=%s,
                    error_category=%s,processed_at=clock_timestamp() where user_id=%s and id=%s returning *""",
                    ("ready" if text else "failed", crypt.encrypt(text.encode()).decode() if text else None,
                     Jsonb(local_facts(text) if text else {}), result.get("error"), user_id, document_id)).fetchone()
                if not row:
                    return {"status": "superseded"}
                version = lease.execute("update users set context_version=context_version+1 where id=%s returning context_version", (user_id,)).fetchone()["context_version"]
                request_ranking(lease, user_id, version)
            return {**metadata(row), "context_version": version, "reused": False}
        finally:
            lease.execute("select pg_advisory_unlock(hashtextextended('careercards:cv-parser',0))")


def cv_excerpt(snapshot, opportunity):
    """Only relevant professional lines leave the server, under separate consent."""
    if not snapshot.preferences.cv_ai_consent:
        return ""
    terms = set(re.findall(r"[\w+#.]{3,}", " ".join([opportunity.title, *opportunity.skills]).casefold()))
    lines = [clean_text(line) for line in snapshot.cv_text.splitlines() if any(term in line.casefold() for term in terms)]
    return "\n".join(lines[:6])[:1200]
