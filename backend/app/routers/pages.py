from pathlib import Path
from urllib.parse import urlsplit

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.config import get_settings

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))

router = APIRouter(tags=["pages"])


def _workspace_redirect(request: Request, path: str):
    frontend = get_settings().frontend_url.rstrip("/")
    target = urlsplit(frontend)
    if not target.scheme or not target.hostname:
        return None
    # Keep the Jinja pages when the frontend is the same host, or when a tester
    # asks for the legacy five-card view with ?legacy=1.
    if request.query_params.get("legacy") == "1":
        return None
    if target.hostname == request.url.hostname and (target.port or (443 if target.scheme == "https" else 80)) == (request.url.port or (443 if request.url.scheme == "https" else 80)):
        return None
    query = request.url.query
    location = f"{frontend}{path}"
    if query:
        location = f"{location}?{query}"
    return RedirectResponse(location, status_code=307)


@router.get("/", response_class=HTMLResponse)
def student_page(request: Request):
    redirect = _workspace_redirect(request, "/")
    if redirect:
        return redirect
    return TEMPLATES.TemplateResponse(request, "student.html", {"frontend_url": get_settings().frontend_url})


@router.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    redirect = _workspace_redirect(request, "/admin")
    if redirect:
        return redirect
    return TEMPLATES.TemplateResponse(request, "admin.html", {})
