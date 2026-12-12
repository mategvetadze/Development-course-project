import atexit
import logging
from uuid import uuid4

from posthog import Posthog

from psycopg.types.json import Jsonb

from app.config import get_settings
from app.db import get_conn

_client: Posthog | None = None
_log_provider = None
logger = logging.getLogger(__name__)
posthog_log_logger = logging.getLogger("careercards.posthog")
posthog_log_logger.addHandler(logging.NullHandler())
posthog_log_logger.propagate = False


def initialize_posthog() -> Posthog | None:
    """Construct the process-wide PostHog client when it is configured."""
    global _client
    settings = get_settings()
    token = settings.posthog_key.strip()
    if not token:
        if settings.app_env != "production":
            logger.warning(
                "POSTHOG_KEY variable required by PostHog is missing or un-configured, "
                "this causes events to be silently missed. This error stops appearing once POSTHOG_KEY is configured"
            )
        return None
    if _client is None:
        _client = Posthog(
            token,
            host=settings.posthog_host,
            enable_exception_autocapture=False,
            disable_geoip=True,
            timeout=3,
            max_retries=0,
            sync_mode=True,
        )
        atexit.register(_client.shutdown)
    return _client


def get_posthog() -> Posthog | None:
    """Return the client constructed when the FastAPI app was built."""
    return _client


def initialize_posthog_log_capture():
    """Export only purpose-built CareerCards operational logs to PostHog."""
    global _log_provider
    settings = get_settings()
    token = settings.posthog_key.strip()
    if not token or _log_provider is not None:
        return _log_provider

    from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
    from opentelemetry.sdk.logs import LoggerProvider
    from opentelemetry.sdk.logs.export import BatchLogRecordProcessor
    from opentelemetry._logs import SeverityNumber

    provider = LoggerProvider()
    exporter = OTLPLogExporter(
        endpoint=f"{settings.posthog_host.rstrip('/')}/i/v1/logs",
        headers={"Authorization": f"Bearer {token}"},
    )
    provider.add_log_record_processor(BatchLogRecordProcessor(exporter))
    operational = provider.get_logger("careercards.operational")

    class OperationalHandler(logging.Handler):
        def emit(self, record):
            # New OTel SDKs removed LoggingHandler. Export only known static
            # product messages, never arbitrary formatted input or exceptions.
            allowed = {"Analytics outbox worker started", "PostHog operational log export configured",
                       "Student card set session created", "Student card decision stored"}
            message = record.getMessage()
            if message in allowed:
                operational.emit(body=message, severity_number=SeverityNumber.INFO,
                                 attributes={"component": str(getattr(record, "component", "application"))[:40]})

    posthog_log_logger.addHandler(OperationalHandler())
    posthog_log_logger.setLevel(logging.INFO)
    _log_provider = provider
    posthog_log_logger.info(
        "PostHog operational log export configured",
        extra={"component": "analytics"},
    )
    return _log_provider


def get_posthog_log_logger() -> logging.Logger:
    """Return the isolated logger whose purpose-built records are exported."""
    return posthog_log_logger


def shutdown_posthog_log_capture() -> None:
    """Flush the dedicated log pipeline during application shutdown."""
    if _log_provider is None:
        return
    try:
        _log_provider.shutdown(timeout_millis=3000)
    except Exception:
        logger.warning("PostHog log flush failed during shutdown")


def capture(distinct_id: str, event: str, properties: dict | None = None, *, timestamp=None, event_id=None) -> bool:
    try:
        client = get_posthog()
        if client is None:
            return False
        accepted = client.capture(
            event,
            distinct_id=distinct_id,
            properties={**(properties or {}), "$insert_id": str(event_id), "$ip": None},
            timestamp=timestamp,
            uuid=event_id,
            options={"process_person_profile": False},
        )
        client.flush()
        return bool(accepted)
    except Exception as error:
        # Do not log SDK exceptions: upstream messages may contain credentials.
        status = getattr(error, "status", None)
        logger.warning("Analytics delivery failed for %s (%s, status=%s); event remains pending",
                       event, type(error).__name__, status if isinstance(status, int) else "unavailable")
        return False


def enqueue(conn, *, distinct_id, event, properties, timestamp=None, event_id=None):
    """Use the SAME transaction as the business write. Delivery happens later."""
    conn.execute(
        """insert into analytics_outbox(id, distinct_id, event, properties, occurred_at)
           values (%s,%s,%s,%s,coalesce(%s,clock_timestamp()))""",
        (event_id or uuid4(), distinct_id, event, Jsonb(properties), timestamp),
    )


def dispatch_pending(limit=20):
    delivered = 0
    with get_conn() as conn:
        with conn.transaction():
            rows = conn.execute(
                """select * from analytics_outbox
                   where delivered_at is null and next_attempt_at <= clock_timestamp()
                   order by occurred_at, id limit %s for update skip locked""", (limit,),
            ).fetchall()
            for row in rows:
                accepted = capture(distinct_id=row["distinct_id"], event=row["event"],
                                   properties=row["properties"], timestamp=row["occurred_at"], event_id=row["id"])
                if accepted:
                    conn.execute("""update analytics_outbox set delivered_at=clock_timestamp(),
                                 attempts=attempts+1, last_error=null where id=%s""", (row["id"],))
                    delivered += 1
                else:
                    conn.execute("""update analytics_outbox set attempts=attempts+1,
                                 last_error='delivery_not_acknowledged',
                                 next_attempt_at=clock_timestamp() + least(3600, 30*power(2,least(attempts,7))) * interval '1 second'
                                 where id=%s""", (row["id"],))
                    break  # avoid hammering a service during an outage
    return delivered
