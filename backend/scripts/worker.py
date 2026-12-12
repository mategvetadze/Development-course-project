"""Browser-independent worker: python -m scripts.worker --once or --loop."""
import argparse
import json
import signal
import threading

from app.analytics import dispatch_pending, initialize_posthog
from app.config import get_settings
from app.jobs import run_pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--once", action="store_true")
    group.add_argument("--loop", action="store_true")
    args = parser.parse_args()
    stop = threading.Event()
    for event in (signal.SIGINT, signal.SIGTERM):
        signal.signal(event, lambda *_: stop.set())
    analytics = initialize_posthog()
    while not stop.is_set():
        try:
            result = run_pass(stop)
            if analytics:
                result["analytics_acknowledged"] = dispatch_pending()
            print(json.dumps({"ok": True, **result}), flush=True)
        except Exception as error:
            print(json.dumps({"ok": False, "error_category": type(error).__name__}), flush=True)
            if args.once:
                raise SystemExit(1) from None
        if args.once:
            break
        stop.wait(get_settings().worker_scan_seconds)
    if analytics:
        analytics.shutdown()


if __name__ == "__main__":
    main()
