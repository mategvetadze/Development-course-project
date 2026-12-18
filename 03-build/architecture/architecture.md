# Architecture — Prometheus / CareerCards

## Backend/AI implementation — 17 December 2026

This section supersedes the dated six-hour, fixed-digest-time and explanation-only
behavior below. The weekly five-card system, anonymous consent/analytics and curator
approval remain intact. No frontend components or live infrastructure changed.

```mermaid
flowchart TD
    A[Authenticated profile + career preferences] --> C[Versioned user context]
    U[Private CV upload] --> P[Bounded isolated parser]
    P --> V[Encrypted extracted text + literal mentions]
    V --> C
    F[Saved/dismissed feedback] --> C
    S[Global two-hour source collection] --> J[Normalized revisioned catalog]
    J --> M[Deterministic filters + optional bounded semantic matching]
    C --> M
    M --> R[Persisted recommendations]
    R --> Q[Manual search results]
    R --> N[Consent/cadence checks]
    N --> I[Due in-app notifications]
    N --> E[Durable SMTP/Gmail outbox]
    J --> G[Source-quoted ka/en summary cache]
```

The existing modular backend remains the architecture. `cv.py` and
`document_parser.py` handle private upload/processing; `recommendations.py` owns
manual/background catalog matching; `summaries.py` owns general summaries;
`routers/career.py` exposes additive endpoints. Existing account, matching, source,
notification and queue modules are extended. All ownership is session-derived.
AI has no tools or publishing/consent authority. No vector service or agents added.

Migration 008 introduces `cv_documents` (one document/user, cascading owner FK),
`search_runs` (owner/context/status), `recommendation_results` (unique owner,
vacancy, context, revision) and `vacancy_summaries` (unique vacancy, revision,
language). Feedback gains notes/public vacancy snapshots and reason codes. Source
rows gain default-interval ownership; evidence gains availability/check time.
Indexes support owner history, due jobs and referenced vacancy lookups. Existing
user JSON preferences accept additive context fields without destructive backfill.
Migrations run through the existing checksummed runner; readiness requires 008.

Collection is global, default every two hours; custom source intervals survive.
Changed collection queues per-user ranking within the same worker pass. The worker
loop checks due jobs every five minutes; GitHub Actions is an opt-in hourly fallback.
Queue leases recover stopped workers, partial indexes avoid duplicate active source/
email jobs, and global scheduler/ingestion locks protect overlapping runners. A
malformed listing can fail its savepoint without discarding valid source siblings.
Periodic bounded checks mark exact 404/410 evidence unavailable; postings return to
review if no recently reachable alternative evidence exists. Absence from an index
does not prove closure. Fourteen-day unseen records also return to review.

Notifications use persisted version/revision matches, rechecking opt-in, profile,
threshold, dismissal and expiry before delivery. Selection and delivery have separate
idempotency keys/states. Daily local delivery uses saved HH:MM and IANA timezone,
default 09:00 Asia/Tbilisi. Quiet hours move it to quiet_end; weekly legacy digest
remains Monday. DST nonexistent wall times round-trip forward, ambiguous times use
the first occurrence. Daily email batches up to 100 due selected items into one
message per local calendar day; instant mode sends each due selected item subject
to caps/quiet hours. There is no empty digest. Changes reschedule future pending
items; disable cancels pending mail/future inbox entries. Already in-flight transport
acceptance cannot be revoked; historical available inbox items remain.

Email outbox distinguishes pending/sending/accepted/uncertain/failed/cancelled.
Provider acceptance is not confirmed delivery. An ambiguous interrupted send is
not retried automatically. An operating supervised worker and configured sender are
external deployment requirements; an API heartbeat alone is not continuous service.

See [API contract](../../docs/API_CONTRACT.md), [AI system](../../docs/AI_SYSTEM.md),
[implementation report](../../docs/IMPLEMENTATION_REPORT.md) and
[backend setup](../../backend/README.md). Historical grading evidence below remains
dated; this implementation does not pass open academic/production gates.

## Workspace update — 16 December 2026

The bilingual Next.js shell separates saved profile, current search, future notification preferences/inbox and account security. The locale cookie controls server rendering; signed-in language changes persist through `/api/me/locale` without incrementing ranking context. The primary search requests `/api/opportunities?personalized=true` against the existing collected opportunity store using persisted account preferences. Guest browsing, saved/history and the anonymous course journey keep their existing ownership and measurement boundaries.

Migration 007 adds account locale and inbox due/cancellation metadata. Background selection schedules inbox visibility and pending email for the saved cadence; preference changes reschedule or cancel future items. Delivery rechecks due time, consent, fit and existing guards. Worker heartbeat and transport configuration inform availability copy, independently from a saved opt-in. No browser timer becomes the scheduler. This UI redesign adds no analytics events: language/draft/filter state remains outside the five-card allowlist and cannot inflate the north-star metric. Detailed contracts, local verification and deployment conditions: [UX implementation](../../docs/ux-implementation.md).

## Expanded implementation — 12 December 2026

This section supersedes the historical Sprint 1 exclusions below by stakeholder request, not discovery evidence. FastAPI remains the only backend. The listed Railway root was inspected and serves Jinja; the expanded canonical UI is Next.js `/`, with `?view=cards` and `?src=friend` preserving the anonymous experiment. No production deployment was performed.

```mermaid
flowchart LR
    UI[Georgian Next.js UI] -->|same-origin /service proxy, HttpOnly cookie| API[FastAPI]
    API --> DB[(PostgreSQL)]
    W[CLI worker / opt-in scheduled Actions] --> DB
    W -->|bounded safe fetch, robots| S[Verified public sources]
    W -->|budgets, provisional prompts| AI[Gemini free tier]
    W -->|verified consent, SMTP TLS or Gmail send| E[Email provider]
    UI -->|five-card allowlist /ingest| P[PostHog EU]
    API -->|transactional analytics outbox| P
```

| Responsibility | Modules and authority |
|---|---|
| Accounts | `accounts.py`, `routers/account.py`: scrypt, hashed sessions, CSRF checks, rate limits, Google code+PKCE (`openid email`) |
| Shared memory | `contracts.py`, `matching.py`: versioned per-user context, explicit preferences and authoritative feedback, bounded reversible inference, row locks/idempotency |
| Collection | `safe_fetch.py`, `connectors.py`, `sources.py`: public-IP DNS pinning, redirects/size/time bounds, robots, exact identity/content hashes, verified employer linkage |
| Publication | Conservative structured facts may publish with unknowns. Ambiguous/model drafts require audited revision-checked curator approval. Legacy adapter requires verified eligibility and an exact deadline |
| Ranking | Deterministic hard filters/components, then optional opted-in top-candidate explanation; cache by user/context/opportunity revision. AI cannot change score or consent |
| Durable work | `jobs.py`, `scripts/worker.py`: DB claims, leases/renew/recover, bounded retry, global scans, per-user recomputation, heartbeat |
| Delivery | `notifications.py`, `routers/email.py`: independent inbox/email preferences, dedup, verified recipients, quiet hours/digests, current eligibility/expiry/consent checked before send |
| Operations | `routers/platform_admin.py`: manual publication, source management, evidence inspection, correction/approval, retry, sender status/test, authorized text import |

`opportunity.v1` separates job/internship/course/hackathon, tri-state eligibility, nullable dates/raw precision, salary/fee/prize and per-field evidence. Unsupported model facts abstain and are flagged. Failed/incomplete scans retain evidence; missing rows do not imply closure. LinkedIn supports supplied text/link import only.

Six logical runtime roles share ordinary code; only extraction and optional explanation call Gemini. Global locks, durable daily request/token reservations, per-minute limits, bounded output/timeout and caching control cost. No paid fallback or arbitrary model database/email tool. Prompts remain provisional pending `docs/prompts/runtime-handoff.txt` in the separate design chat.

API and worker share server-only `DATABASE_URL`, Google/SMTP credentials and `TOKEN_ENCRYPTION_KEY`; browser configuration contains only public API/PostHog settings. Exact names/callbacks are in `backend/.env.example` and `backend/README.md`. Inspect then apply additive migrations 005–006; never initialize a nonempty schema blindly.

Local loop checks due work every five minutes; source default cadence is six hours. Prepared public-repository Actions runs six-hourly only after configuration and merge to the default branch, and is disabled by default. Schedules can be delayed/dropped; this is not a continuous uptime promise. Email acceptance is not delivery; ambiguous attempts become uncertain without automatic resend. Analytics outbox has its own delivery lifecycle. Actual verification and remaining gates: `docs/testing-handoff.md`.

## Historical Sprint 1 diagram

```mermaid
flowchart LR
    N[Student phone / browser] -->|opens five-card set| UI[Next.js frontend / Vercel]
    C[Curator phone / browser] -->|publishes verified cards| UI
    UI -->|GET /api/sets/latest and publish/decide calls| API[FastAPI backend / Render]
    API -->|reads latest set| DB[(Neon Postgres)]
    API -->|read and write card sets, cards, decisions| DB
    UI -->|open and view events| PH[PostHog]
    API -->|publish, decision, completion events| PH
    UI -->|Apply link| JOB[Original employer listing]
```

**Implementation note:** `app/lib/cards.ts` calls FastAPI `GET /api/sets/latest`; it does **not** connect directly to Neon. The same FastAPI backend handles curator publishing, session start, decision restoration, decisions and completion persistence. Browser events go to PostHog through the `/ingest` reverse proxy; FastAPI uses a durable outbox for server events.

## The stack, one line per layer

| Layer | Choice | Why this is deployable by the Week 7 gate |
|---|---|---|
| Hosting (phone UI) | Vercel, root directory `app/` | Managed Next.js deployment; deploy configuration is limited to environment variables and a GitHub connection (MG/AP own build work) |
| App framework | Next.js 15 / React (TypeScript), `app/` | Existing student and curator pages in the repo can be deployed without rewriting the UI |
| API / backend hosting | FastAPI Python, `backend/`, on Render | Routes and requirements already exist; host needs Postgres, PostHog and CORS settings |
| Database | Neon Postgres | Schema already supplied at `backend/sql/schema.sql` and database access code is present |
| Analytics | PostHog | Mandatory for course; Python server-side capture is in `backend/app/analytics.py`, browser capture is called from `app/components/StudentCardSet.tsx` |
| Messages out | None | No step requires email, SMS or WhatsApp in this MVP |
| Sign-in | No student accounts; random anonymous id; curator admin token | Five anonymous decisions require no login; publishing is protected by `ADMIN_TOKEN` on the API |

**Layers deliberately excluded from Sprint 1:** scraping, student login, outbound messages, AI matching, files/CV uploads, employer accounts.

## The journey through the stack

| Step | Layer that handles it | Event fired |
|---|---|---|
| 1 | Curator form in Next.js -> FastAPI `POST /api/publish` -> Neon `card_sets` and `cards` | `curator_publishes_card_set` (server, after write) |
| 2 | Next.js home page loads five cards through FastAPI and renders them on phone | `student_opens_card_set` (browser, once per page load) |
| 3 | Next.js card components reveal requirements, pay, hours and deadline | `student_views_card` (browser, once per card in view) |
| 4 | Apply/Skip -> FastAPI `POST /api/decide` -> Neon `decisions`; Apply also opens original listing | `student_decides_card` (server, after saved new decision) |
| 5 | FastAPI detects fifth distinct saved decision and returns apply summary to UI | `student_completes_card_set` (server, with `ms_total`) |

## Secrets and data

- **Secrets live in deployment environment settings**, locally in `backend/.env` (`DATABASE_URL`, `ADMIN_TOKEN`, `POSTHOG_KEY`, `POSTHOG_HOST`, `CORS_ORIGINS`) and `app/.env.local` (`NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST` as applicable). `.gitignore` contains `.env`, `.env.*` and `app/.env.*`, with examples excepted; verified in this ZIP. No real tokens belong in commits, event properties, client-readable environment variables, or public screenshots.
- **Data:** Neon tables `card_sets`, `cards` (opportunity facts) and `decisions` (`anonymous_id`, decision, reason, time). No name, email, phone number or CV in the application data or event properties. Treat the pseudonymous id as linkable usage data, not as a real identity.
- **Curator access:** Use `/admin` with the password-style input; FastAPI checks `X-Admin-Token` on Publish. The deprecated `/admin/[token]` URL route is removed so tokens do not appear in URLs or browser history. Keep this token private and do not include it in frontend environment variables.
- **Deploy-day risk / first fix:** `app/components/StudentCardSet.tsx` imports the **existing** `@/lib/posting-client` helper. This is not a missing-file error. The actual unverified risks are Vercel `NEXT_PUBLIC_API_URL`, PostHog browser key, Render/Neon migrations, HTTPS CORS and cross-service reachability. Verify `/health/ready` and the five-decision production walk on a phone before marking the gate passed.
