from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query, Request
from posthog import identify_context

from app.config import get_settings
from app.schemas import DecideRequest, SessionRequest
from app.accounts import current_user
from app.db import get_conn
from uuid import uuid4


def require_admin(x_admin_token: str | None = Header(default=None)):
    expected = get_settings().admin_token
    if not expected or not compare_digest(expected.encode(), (x_admin_token or "").encode()):
        raise HTTPException(status_code=404, detail="Not found")


def identify_student_query(
    anonymous_id: Annotated[str, Query(min_length=1, max_length=128)],
    request: Request,
) -> str:
    """Identify the active PostHog request context with the browser's stable UUID."""
    anonymous_id = metric_identity(request, anonymous_id)
    identify_context(anonymous_id)
    return anonymous_id


def identify_student_session(body: SessionRequest, request: Request) -> SessionRequest:
    """Identify the active PostHog request context before handling a session request."""
    body = body.model_copy(update={"anonymous_id": metric_identity(request, body.anonymous_id)})
    identify_context(body.anonymous_id)
    return body


def identify_student_decision(body: DecideRequest, request: Request) -> DecideRequest:
    """Identify the active PostHog request context before handling a decision."""
    body = body.model_copy(update={"anonymous_id": metric_identity(request, body.anonymous_id)})
    identify_context(body.anonymous_id)
    return body


StudentQueryId = Annotated[str, Depends(identify_student_query)]
StudentSession = Annotated[SessionRequest, Depends(identify_student_session)]
StudentDecision = Annotated[DecideRequest, Depends(identify_student_decision)]


def metric_identity(request, anonymous_id):
    """Keep the first linked browser's metric ID across authenticated devices.

    This mapping is measurement-only; it never grants private resource access,
    rewrites historical completions or merges browser histories after the fact.
    """
    user = current_user(request)
    if not user:
        return anonymous_id
    with get_conn() as conn:
        conn.execute("select id from users where id=%s for update", (user["id"],))
        row = conn.execute("select anonymous_id from account_metric_identities where user_id=%s", (user["id"],)).fetchone()
        if row:
            return row["anonymous_id"]
        collision = conn.execute("select 1 from account_metric_identities where anonymous_id=%s", (anonymous_id,)).fetchone()
        canonical = str(uuid4()) if collision else anonymous_id
        conn.execute("insert into account_metric_identities(user_id,anonymous_id) values (%s,%s)", (user["id"], canonical))
        return canonical
