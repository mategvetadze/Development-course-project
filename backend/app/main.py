import asyncio
from contextlib import asynccontextmanager, suppress
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from posthog.integrations.asgi import PosthogASGIMiddleware

from app.analytics import (
    dispatch_pending,
    get_posthog_log_logger,
    initialize_posthog,
    initialize_posthog_log_capture,
    shutdown_posthog_log_capture,
)
from app.config import get_settings
from app.routers import decide, health, pages, publish, sets

settings = get_settings()
posthog_client = initialize_posthog()
posthog_log_provider = initialize_posthog_log_capture()
posthog_log_logger = get_posthog_log_logger()


@asynccontextmanager
async def lifespan(app):
    async def deliver():
        while True:
            try:
                await asyncio.to_thread(dispatch_pending)
            except Exception:
                logging.getLogger(__name__).warning("Analytics worker unavailable; retrying later")
            await asyncio.sleep(15)
    worker = asyncio.create_task(deliver()) if posthog_client else None
    if worker:
        posthog_log_logger.info(
            "Analytics outbox worker started",
            extra={"component": "analytics_outbox"},
        )
    try:
        yield
    finally:
        if worker:
            worker.cancel()
            with suppress(asyncio.CancelledError):
                await worker
        if posthog_client:
            try:
                posthog_client.flush()
            except Exception:
                logging.getLogger(__name__).warning("PostHog flush failed during shutdown")
        if posthog_log_provider:
            shutdown_posthog_log_capture()

app = FastAPI(
    title="CareerCards API",
    description="Python backend for Prometheus Sprint 1 journey (publish 5 cards → apply/skip → summary).",
    version="0.1.0",
    lifespan=lifespan,
)

app.state.posthog = posthog_client

if posthog_client:
    app.add_middleware(PosthogASGIMiddleware, client=posthog_client)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Admin-Token"],
)

app.include_router(pages.router)
app.include_router(health.router)
app.include_router(sets.router)
app.include_router(publish.router)
app.include_router(decide.router)

_static = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(_static)), name="static")
