from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query
from posthog import identify_context

from app.config import get_settings
from app.schemas import DecideRequest, SessionRequest


def require_admin(x_admin_token: str | None = Header(default=None)):
    expected = get_settings().admin_token
    if not expected or not compare_digest(expected.encode(), (x_admin_token or "").encode()):
        raise HTTPException(status_code=404, detail="Not found")


def identify_student_query(
    anonymous_id: Annotated[str, Query(min_length=1, max_length=128)],
) -> str:
    """Identify the active PostHog request context with the browser's stable UUID."""
    identify_context(anonymous_id)
    return anonymous_id


def identify_student_session(body: SessionRequest) -> SessionRequest:
    """Identify the active PostHog request context before handling a session request."""
    identify_context(body.anonymous_id)
    return body


def identify_student_decision(body: DecideRequest) -> DecideRequest:
    """Identify the active PostHog request context before handling a decision."""
    identify_context(body.anonymous_id)
    return body


StudentQueryId = Annotated[str, Depends(identify_student_query)]
StudentSession = Annotated[SessionRequest, Depends(identify_student_session)]
StudentDecision = Annotated[DecideRequest, Depends(identify_student_decision)]
