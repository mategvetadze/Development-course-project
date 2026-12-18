# CareerCards backend (Python / FastAPI)

## Backend/AI phase — 17 December 2026

Apply additive migration **008** before this API and worker. It adds private CV,
search/recommendation/summary persistence, richer feedback and source availability.
Migrations 001–007 and anonymous course tables are unchanged; existing profile data
is preserved. Read [API contract](../docs/API_CONTRACT.md),
[AI system](../docs/AI_SYSTEM.md), [architecture](../03-build/architecture/architecture.md),
and [implementation/audit handoff](../docs/IMPLEMENTATION_REPORT.md).
This section supersedes older six-hour/fixed-time/explanation-only descriptions below.

Install the updated `requirements-dev.txt` / matching `requirements.lock` (includes
pypdf 7.4.0 and defusedxml 0.7.1). CV requires a stable `TOKEN_ENCRYPTION_KEY`, shared
between API and worker. No new storage bucket, vector service or queue broker.
Original files are discarded; extracted text is encrypted in PostgreSQL.
Upload accepts raw PDF/DOCX bytes (default max 5 MiB), not multipart or JSON.

Inspect then apply to an explicitly verified database using the commands below.
Never point test commands at shared/production data. Migration 008 preserves custom
source intervals; historical six-hour defaults adopt the two-hour system default.
Admin interval changes opt that source out of the default. Prefer reviewed forward
fixes over dropping tables containing user data; never edit applied migrations.

Run `python -m scripts.worker --loop` in an independently supervised backend process
for five-minute queue checks. Ingestion runs only when each source is due. This is
the mode for timely discovery-following alerts and saved digest times. The opt-in
GitHub Actions workflow is now hourly as a **coarser fallback**; source intervals
stay two hours. It can delay mail until its next invocation or longer under backlog,
and cannot promise immediate/exact-time delivery. It remains disabled without
`OPPORTUNITY_WORKER_ENABLED=true` on the default branch and configured secrets.
No worker/workflow was activated or deployed, and no paid service was created.

New settings in `.env.example`: `DISCOVERY_INTERVAL_SECONDS` (default 7200),
`SOURCE_STALE_DAYS` (14), `SEMANTIC_CANDIDATES` (3), `CV_MAX_BYTES` (5242880),
`CV_PARSE_TIMEOUT_SECONDS` (15). Existing source batch/Gemini daily budgets still
apply; configure capacity for the actual user count. Manual catalog matching works
without AI. Summaries/semantic matches defer honestly without provider configuration,
confirmed free tier or quota. Email needs verified recipient, opt-in, configured TLS
SMTP/Gmail sender and worker. Accepted remains distinct from confirmed delivery.

Configure the `/service` frontend/reverse proxy to permit the selected upload size
and a timeout exceeding the 20-second upload + 15-second parse limits. The existing
JSON helper is unsuitable for file bodies. No frontend components changed. The next
frontend phase must expose separate CV/AI consent and update its privacy copy.

Boundary checks only: set `TEST_DATABASE_URL` to a disposable loopback
`careercards_test*` database and run
`python -m unittest discover -s tests -p test_career_context.py -v`.
Also `python -m compileall -q app scripts` and `python -m pip check`.
Readiness requires migration 008; no shared database was migrated in this session.

FastAPI remains the only application backend: five curated decisions plus private accounts/preferences, grounded opportunity feeds, source ingestion, Gemini drafts, durable workers and consent-controlled notifications. Next.js in `app/` is the expanded Georgian UI; these Jinja pages remain a supported legacy entry point.

## Current development commands (16 December 2026)

Use Python 3.12. From `backend/`, create a virtual environment, then install the **matching lockfile**:

```powershell
python -m venv .venv-local
.venv-local/Scripts/python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
# Configure an inspected disposable/local development DATABASE_URL first.
.venv-local/Scripts/python -m scripts.migrate
.venv-local/Scripts/python -m scripts.migrate --apply --expect-database YOUR_VERIFIED_DATABASE_NAME
.venv-local/Scripts/python -m uvicorn app.main:app --reload --port 8000 --no-access-log
```

Start browser-independent work in another terminal from `backend/`:

```powershell
.venv-local/Scripts/python -m scripts.worker --once
.venv-local/Scripts/python -m scripts.worker --loop
```

The session's existing ignored interpreter is `.venv/test/Scripts/python.exe`; its separate disposable DB is `careercards_test_platform` on loopback port 55439. Port 8000 was unavailable in this managed session, so a local diagnostic API ran on 55443. Change `NEXT_PUBLIC_API_URL`, `PUBLIC_API_URL` and registered OAuth callbacks together when choosing other ports. The supplied Neon target was inspected read-only; local tests never reset or truncate it.

The migration command defaults to inspection (database/schema/role, columns, constraints and checksum history, never connection passwords). On an empty schema it installs `schema.sql`, records detected 001–004 baseline, then applies 005–008. On an existing schema it detects complete historical upgrades and applies missing migrations; a partial/incompatible upgrade fails for review. It never blindly runs the base schema over existing tables. `--expect-database` must match the inspected name. Migration files already applied must not be edited.

### Saved-profile and notification update (16 December)

Apply additive migration `007_notification_delivery_and_locale.sql` before running the updated API and worker. It stores the account's `ka`/`en` locale and each inbox notification's `available_at`/`cancelled_at`. Readiness checks require these columns. Existing notifications remain visible; existing preferences are preserved. New accounts explicitly start with automatic notifications paused.

`GET /api/opportunities?personalized=true` requires a signed-in account and a saved profile (401/409 otherwise). It uses that account's persisted preferences, does not replace its category choices with request filters, excludes known ineligible items and requires a positive preference fit above the base score. Ordinary public browsing remains available. Search reads collected listings; it does not synchronously crawl providers or require a model call.

`POST /api/me/locale` accepts `{"locale":"ka"}` or `{"locale":"en"}` without changing profile/context versions. Email verification, reset, match messages and unsubscribe confirmation use the account locale. Source text is preserved. Notification-preference saves return the updated account atomically; future inbox and pending email delivery are rescheduled when cadence changes, and disabling cancels future pending items. Historical delivered inbox items remain accessible.

Inbox and email both respect cadence, quiet hours and opt-out. Daily delivery becomes available at the next saved local time and IANA timezone (default 09:00 Asia/Tbilisi, subject to quiet hours); weekly remains supported. Instant means after an actual background discovery/selection pass and quiet hours, not continuous source discovery. A stale queued job rechecks its updated due time before sending. Per-user/opportunity deduplication and delivery-time eligibility checks remain in force. `/api/account/configuration` reports the actual recent worker heartbeat and transport configuration; a saved opt-in alone does not establish an operating scheduler. See [UX verification and deployment handoff](../docs/ux-implementation.md).

## Configuration and real integrations

All names and safe defaults are in `.env.example`. Keep the same `TOKEN_ENCRYPTION_KEY` on API and worker; generate it once using the example command. Never commit the resulting key, database URL, OAuth tokens or local env files.

| Capability | Server configuration |
|---|---|
| Database / curator | `DATABASE_URL`, `ADMIN_TOKEN`, `APP_ENV` |
| Canonical origins / sessions | `FRONTEND_URL`, `PUBLIC_API_URL`, `CORS_ORIGINS`, `SESSION_DAYS` |
| PostHog | exact one-line project `POSTHOG_KEY`, matching EU/US `POSTHOG_HOST`, `INTERNAL_ANONYMOUS_IDS` |
| Google sign-in | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, exact registered `GOOGLE_REDIRECT_URI` |
| Gemini | server-only `GOOGLE_API_KEY`, configurable `GEMINI_MODEL`, `GEMINI_FREE_TIER_CONFIRMED` |
| AI budgets | `AI_DAILY_REQUESTS`, `AI_DAILY_TOKENS`, `AI_REQUESTS_PER_MINUTE`, `AI_MAX_INPUT_CHARS`, `AI_MAX_OUTPUT_TOKENS` |
| Worker / sources | `SOURCE_MAX_LISTINGS`, `WORKER_LEASE_SECONDS`, `WORKER_SCAN_SECONDS`, `WORKER_MAX_JOBS` |
| SMTP over TLS | `EMAIL_TRANSPORT=smtp`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_SSL`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM` |
| Gmail API sender | `EMAIL_TRANSPORT=gmail`, Google client settings, `GOOGLE_SENDER_REDIRECT_URI`, `TOKEN_ENCRYPTION_KEY`; connect in Admin → Email |
| Delivery limits / explicit test | `EMAIL_DAILY_LIMIT`, `TEST_EMAIL_RECIPIENT` |

Google Cloud Console: configure an OAuth consent screen and a **Web application** client. Add `http://localhost:3000` as a JavaScript origin. Prefer `http://localhost:3000/service/api/account/google/callback` as the exact login redirect; register exactly the value of `GOOGLE_REDIRECT_URI`. For the optional sender connection add `http://localhost:3000/service/api/admin/email/google/callback`. Production callbacks use the actual frontend HTTPS origin plus those `/service/...` paths, keeping session cookies on one origin. The owner supplied an already registered `http://localhost:8000/api/account/google/callback`; this also works locally when both browser and API use the hostname `localhost` because cookies are shared across ports. Do not mix `localhost` with `127.0.0.1` for that callback. Add intended test users while the consent screen is in Testing. Sign-in scopes are only `openid email`; sender scope is only `gmail.send`, with encrypted refresh-token storage and explicit revocation. Test-mode refresh-token expiry/reverification remains subject to Google's account policy. No student inbox-read permission is requested.

The pilot's SMTP adapter supports a sender-provided app password when the chosen provider permits it. For personal Gmail, enable 2-Step Verification and create a distinct App Password; never use the normal account password. Receiving mail at Gmail does not itself require Google OAuth. A real authorized SMTP test was accepted by the sender, but OAuth login still requires an interactive owner/browser walk. Provider acceptance and confirmed inbox delivery are different states.

Gemini model listing accepted the supplied credential. `gemini-2.5-flash-lite` rejected generation as unavailable to new users; `gemini-3.5-flash-lite` passed a real bounded structured explanation on the owner's billing-disabled project. [Official pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) lists its text input/output as free; active project rate/quota values must still be checked in [AI Studio](https://aistudio.google.com/rate-limit). There is no paid fallback or paid search tool. Daily reservations count failed attempts conservatively. Source extraction is content/prompt/model cached; explanations are cached by user/context/candidate revision. Unsupported claims abstain and remain curator-review drafts. Provisional prompts await the separate design chat described in `../docs/prompts/runtime-handoff.txt`.

## Source and admin operation

Run a worker pass to seed/scan the registry. Admin supports enabling sources, scan intervals, queued scans, sanitized original evidence/provenance, JSON corrections, explicit approval/rejection, failed-job retry, authorized text import and manual five-card publication. `jobs.ge`, `HR.ge`, TBC's officially linked SmartRecruiters pages, Bank of Georgia's officially linked HireHive pages and BTU's public WordPress feed were exercised on real detail evidence. Blocked API paths are not bypassed; independently permitted official public ATS pages are used. LinkedIn has only user-supplied URL/text import, no session cookies or automated scraping. A provider recap stays in review, not a fabricated open event.

The registry defaults to two-hour scans; a local loop considers due jobs every five minutes. Collection is global, then personalized ranking reuses normalized data. Leases renew while active and recover after a crash. Partial unique indexes prevent simultaneous active jobs per source or email row. Evidence/content hashes and notification unique keys make retries idempotent. No browser polling schedules work. `/health` is liveness; `/health/ready` checks platform columns and reports an actual worker heartbeat, which may still be absent/stale even when the API is healthy.

The prepared `.github/workflows/opportunity-worker.yml` runs hourly at minute 23, only after `OPPORTUNITY_WORKER_ENABLED=true` is set. The repository was verified public; [GitHub documents free standard hosted runners for public repositories](https://docs.github.com/en/actions/concepts/billing-and-usage). Schedules run from the default branch, can be delayed/dropped under load, and can be disabled after 60 days without activity; see [official schedule rules](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). This is recurring scanning, not an always-running process or verified 24/7 uptime. No account secrets/variables were uploaded and the workflow was not enabled or deployed. Set its listed secrets/variables after reviewing the target schema. Free Render services can sleep and block SMTP ports; schedule sending from the prepared worker or use the Gmail API transport, not a keep-alive workaround. Keep the existing Railway API unless an actual hosting change is separately chosen.

Email rows use pending/sending/accepted/uncertain/failed/cancelled states. Daily and weekly digests batch valid pending matches. Recheck opt-in, verified account, current fit, dismissal, deadline, quiet hours and limits immediately before delivery. A crash or ambiguous transport failure after send becomes `uncertain` and is not blindly retried; SMTP/Gmail do not provide application-level exactly-once delivery. Verification/reset links are encrypted in the outbox and expire after 30 minutes. Unsubscribe GET shows confirmation so link scanners do not change consent.

## Verification

See the [focused independent audit](../docs/FOCUSED_BACKEND_AUDIT.md) for current execution evidence and remaining live-integration limits.

```powershell
# TEST_DATABASE_URL must be a disposable loopback careercards_test* database.
python -m compileall -q app scripts tests
python -m unittest discover -s tests -v
```

Do not point destructive test fixtures at Neon. The existing test harness creates/drops isolated schemas only after enforcing the loopback/name guard. The course gate, 20+ AI cases, calibrated human judging, production PostHog/DB reconciliation and phone-on-mobile-data walk remain separate owner/team work; local smoke checks do not satisfy them.

## Pages (Jinja2)

| Path | What |
|---|---|
| `GET /` | Student UI (apply / skip) |
| `GET /admin` | Curator UI (enter admin token, publish 5 cards) |

## Endpoints

| Method | Path | Auth | What |
|---|---|---|---|
| GET | `/health` | — | liveness |
| GET | `/api/sets/latest` | — | latest published set + 5 cards |
| POST | `/api/publish` | header `X-Admin-Token` | insert set + 5 cards; fires `curator_publishes_card_set` |
| POST | `/api/decide` | — | save apply/skip; fires `student_decides_card`; on 5th decision fires `student_completes_card_set` |

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# fill DATABASE_URL, ADMIN_TOKEN, optional POSTHOG_*
```

Inspect and apply migrations using the current commands above. Do not paste `schema.sql` into a nonempty Neon database.

```bash
uvicorn app.main:app --reload --port 8000
```

Docs: http://127.0.0.1:8000/docs

## Frontend

Point Next.js at this API with `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` in `app/.env.local`.

## Deploy on Railway (Week 7)

The repo is a monorepo. If Railway builds from the **repo root**, Railpack fails with “could not determine how to build.” Point the service at **`backend/`**.

### Click path

1. Railway → **New Project** → **Deploy from GitHub** → pick `Development-course-project`.
2. Open the service → **Settings** → **Root Directory** → set to `backend` → Save.
3. **Variables** (same names as `.env.example`):

| Variable | Value |
|---|---|
| `DATABASE_URL` | Neon connection string (`sslmode=require`) |
| `ADMIN_TOKEN` | long random string (save it; curator URL uses it) |
| `APP_ENV` | `production` |
| `CORS_ORIGINS` | your frontend origin(s), comma-separated (e.g. `https://….vercel.app` or Netlify URL) |
| `FRONTEND_URL` | actual canonical frontend HTTPS origin |
| `PUBLIC_API_URL` | API HTTPS origin used for public unsubscribe links |
| `TOKEN_ENCRYPTION_KEY` | generated Fernet key, identical on API and worker |
| `POSTHOG_KEY` | exact one-line project ingestion key (required in production) |
| `POSTHOG_HOST` | `https://eu.i.posthog.com` |

4. With the intended database configured, run `python -m scripts.migrate` and review the target/history, then `python -m scripts.migrate --apply --expect-database YOUR_VERIFIED_DATABASE_NAME`.
5. **Deploy** again. Open `https://YOUR-SERVICE.up.railway.app/health` — should return `{"ok":true,...}`.
6. Put that base URL in the team README / set frontend `NEXT_PUBLIC_API_URL` to it.

Start command (in `railpack.json` — Railpack does **not** read `Procfile`):

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

If the build still says “No start command detected”, set it manually in Railway → service → **Settings** → **Deploy** → **Custom Start Command** to that same line, then redeploy.

### Also works on Render

`render.yaml` at the repo root already sets `rootDir: backend`. Use that if Railway free tier is awkward.
