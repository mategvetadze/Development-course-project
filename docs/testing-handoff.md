# Implementation testing handoff — 12 December 2026

**17 December backend phase:** current API/AI/database behavior and bounded checks
are documented in [implementation report](IMPLEMENTATION_REPORT.md) and
[progress record](backend-progress.md). A separate comprehensive audit is still
required; the older test counts below were not rerun or newly certified this phase.

Branch: `codex/careercards-student-product`, base `main`; starting prompt-document commits retained. This is observed implementation evidence, not a course evaluation, usability study or production release.

## Observed checks

| Check | Actual result |
|---|---|
| Existing backend suite plus three focused platform smokes | 39 tests passed on disposable loopback PostgreSQL; affected platform (3) and deployment/readiness (4) checks passed again after fixes |
| Frontend unit tests | 14 passed, 1 optional real-HTTP test skipped; real HTTP is covered separately below |
| Existing Playwright suite | 4 passed: empty state, historical prototype, mobile publication → five persisted choices → completion → reload, restore/write outages and retry. DB assertions retain one qualifying test completion/event |
| Build/lint/types | Next.js production build, lint and TypeScript checks passed. Node 24 and Python 3.12 locally; CI retains Node 22/Python 3.12 |
| Actual local UI/API walk | Registration/profile save, save/reload, profile persistence, no-results, native dialog Escape/return focus, 375px layout and light/dark views passed; no browser page errors |
| Category render | Explicit synthetic browser-only course/hackathon responses rendered fee/prize separately from salary; no fake listings inserted into the real source feed |
| Source integration | All six enabled registry entries yielded real detail evidence: jobs.ge, HR.ge, TBC official SmartRecruiters, Bank of Georgia official HireHive, BTU course and hackathon WordPress results |
| Re-fetch/dedup | One existing jobs.ge detail fetched again (HTTP 200); same opportunity ID, unchanged evidence count, repeated ingest reported no content change |
| Worker without browser | Bounded CLI `--once` completed two jobs and persisted heartbeat. Isolated test recovered an expired lease and repeated selection produced one notification; email opt-out queued none, email-only opt-in queued one without inbox display |
| Gemini | Credential/model listing succeeded. Actual structured ranking and extraction succeeded with `gemini-3.5-flash-lite`; unsupported claims removed/flagged, extraction remains review-only |
| Real email | One explicitly configured SMTP test accepted by Gmail transport. No claim of inbox delivery; product-user alert delivery has not been externally walked |
| Design gates | Hardcode lint: 7 files clean; theme references: 52 defined tokens, no floating references. Rendered snapshot state check: 86 element/state observations passed in each of light/dark; this checks sampled controls, not full WCAG certification |

The skill's original state script could not resolve Playwright from its own package. An unchanged copy in ignored app test artifacts used the installed browser and the actual product snapshots. The kit-wide accuracy report targets its sample/golden applications, so it was not treated as product evidence or run as an exhaustive unrelated suite. Screenshots/snapshot/test artifacts stay ignored. Initial Windows sandbox teardown could not close its server tree; the same four tests completed normally with process-management access. No test assertions were removed to obtain a pass.

Observed failures retained: old Gemini 2.5 model rejected new-project generation despite appearing in model listing; legacy SDK structured schema returned 400; early extraction had unsupported assertions/invalid output and provider 503s. Current schema/evidence abstention fixes subsequently produced successful real drafts. Failed attempts still consume conservative daily reservations. This is not a measured accuracy score or a 20-case eval. Current default budget is 15 attempts/100,000 reserved tokens per day, 2 requests/minute, one concurrent request; it can be exhausted during further testing. Do not reset it to evade limits.

## Contracts and critical regression paths

- `Opportunity` is `opportunity.v1`: job/internship/course/hackathon, tri-state student eligibility, exact nullable date plus raw text/precision, distinct salary/fee/prize, field evidence. Never convert unknown to eligible or invent a year. Legacy five-card adapter rejects learning categories and unresolved eligibility/deadline.
- `UserPreferenceContext` is `user-context.v1`, per account and monotonically versioned. Private APIs derive ownership from hashed HttpOnly sessions, not supplied user IDs. Feedback has a globally unique event UUID; retry is idempotent and cross-user reuse conflicts. Explicit preferences override bounded inference; reset reverses it. Exercise parallel feedback/profile changes and multiple sessions in deeper testing.
- `/api/opportunities` supports category/group, query/city/workplace, sort, page/page_size, saved/history/explore. Candidate pool is capped at 2,000 and truncation is exposed. Category override changes only the request view. Unknown hard-constraint facts remain caveats; they do not authorize verified eligible email.
- `/api/account/*`, `/api/me/*` implement register/login/logout, verify/reset, preferences, inspect/reset memory, reset profile, delete, Google start/callback. Notification changes increment context version and schedule fresh work. Inspect email consent, CSRF/origin checks, session expiration, delete during running work and Google linking collisions.
- Additive five-card session/decide responses return `metric_anonymous_id`. First account-linked anonymous metric ID is reused across authenticated devices; historical rows are not reassigned. Preserve DB-clock start/finish, per-student-set lock, duplicate suppression, synchronous Apply window and restoration. Feed/learning actions never emit five-card completion.
- Worker state: pending/running/deferred/succeeded/failed; persisted leases/checkpoints and unique active source/email jobs. Evidence/canonical identity and notification `(user, opportunity)` uniqueness prevent duplicates. Review crash/lease overlap and AI daily/cooldown behavior in the deeper chat.
- Email state: pending/sending/accepted/uncertain/failed/cancelled. Current consent, verification, fit, dismissal, deadline, quiet hours and limits are rechecked before send. SMTP has no exactly-once guarantee: uncertain sends are not automatically resent. Test digest batching, opt-out between enqueue/send, sender reconnect/revoke, and restart after acceptance.
- Admin requires the shared secret on every protected call. Review original evidence, revision conflicts, approved corrections, expiry, LinkedIn supplied-text import, source enable/disable/SSRF and retry. Shared-token audit cannot identify an individual teammate.

## Reproduce locally

See `backend/README.md` and `app/README.md` for clean installation. Existing ignored session interpreter: `backend/.venv/test/Scripts/python.exe`. Local development DB is `careercards_test_platform`, loopback port 55439; destructive test fixtures require a separate `careercards_test*` DB/schema. Supplied Neon was inspected read-only and never migrated/reset/tested destructively.

From `backend/`:

```powershell
.venv/test/Scripts/python.exe -m scripts.migrate
# Review target; only apply on the intended database:
.venv/test/Scripts/python.exe -m scripts.migrate --apply --expect-database careercards_test_platform
.venv/test/Scripts/python.exe -m uvicorn app.main:app --port 55443 --no-access-log
# In another terminal, same server env:
.venv/test/Scripts/python.exe -m scripts.worker --loop
```

From `app/`, keeping frontend origin `http://localhost:3000`:

```powershell
$env:NEXT_PUBLIC_API_URL='http://127.0.0.1:55443'
npm.cmd run dev
```

Port 8000 was unavailable here. For diagnostics on frontend 55441/API 55440 we also changed `FRONTEND_URL`, `CORS_ORIGINS`, `PUBLIC_API_URL` together in process env; otherwise CSRF rejection is correct. A built frontend must be rebuilt after API/public-env changes. For E2E use `TEST_DATABASE_URL`, `TEST_PYTHON`, installed Chromium and build API 55440, then `npm.cmd run test:e2e`. Full CI commands remain in `.github/workflows/technical-checks.yml`.

Server env names: `DATABASE_URL`, `ADMIN_TOKEN`, `APP_ENV`, `FRONTEND_URL`, `PUBLIC_API_URL`, `CORS_ORIGINS`, `POSTHOG_KEY`, `POSTHOG_HOST`; optional integrations use `GOOGLE_API_KEY`, `GEMINI_MODEL`, `GEMINI_FREE_TIER_CONFIRMED`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`, `EMAIL_TRANSPORT`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM`, `TEST_EMAIL_RECIPIENT`, `TOKEN_ENCRYPTION_KEY`. Limits and optional Gmail sender settings are in `backend/.env.example`. Browser uses only `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST`, `NEXT_PUBLIC_POSTHOG_REGION`. Never paste env values into the testing chat or test output.

## External work still pending

1. Independent prompt-design conversation: paste `docs/prompts/runtime-handoff.txt` with the referenced brief. No attached chat was contacted. Runtime extraction/ranking prompts are provisional and versioned.
2. Google OAuth owner/browser login. Supplied callback is `http://localhost:8000/api/account/google/callback`; port 8000 was unavailable here. Register `http://localhost:3000/service/api/account/google/callback` as an additional authorized redirect and set `GOOGLE_REDIRECT_URI` to it for the documented alternate-port run. Use JavaScript origin `http://localhost:3000` and intended test users. Production uses actual frontend HTTPS `/service/api/account/google/callback`. Optional sender OAuth separately uses `/service/api/admin/email/google/callback` and `gmail.send`; SMTP does not require this grant.
3. Hosted scheduling: `.github/workflows/opportunity-worker.yml` is prepared, disabled unless repo variable `OPPORTUNITY_WORKER_ENABLED=true`, and runs from the default branch. Configure its named server secrets/variables against an inspected hosted schema after review/merge. No secrets uploaded, workflow enabled, deployment or hosting migration performed. Public repository standard runners are free; schedule is six-hourly, may delay/drop and becomes inactive under GitHub policy. It is not continuous uptime. Render Free sleeps and blocks SMTP 25/465/587; use the independent worker or Gmail API for that host, as documented.
4. New Next.js UI deployment, deliberate additive hosted migration, HTTPS/proxy/session/OAuth checks, actual verified opted-in match email and unsubscribe/reconnect walk. Existing Railway root serves legacy Jinja. Do not infer deployment from this PR.
5. Labs 8/9 and Milestone 2: 20+ representative source/AI cases, deterministic code checks plus calibrated human judging, observed failures and measured SLO. Include partial dates, contradictory requirements, prompt injection, stale facts, dedup across exact employer linkage and unsupported source changes. BTU results can be recaps; no current learning opportunity was invented to populate the feed.
6. Lab 7: phone with mobile data → five decisions → real production PostHog Activity → equal independent DB/PostHog distinct-student counts with identical filters/windows → logged-out shareable trend/journey/retention dashboard. All remain unverified. No fabricated users/counts/evaluation grades or teammate attribution.
