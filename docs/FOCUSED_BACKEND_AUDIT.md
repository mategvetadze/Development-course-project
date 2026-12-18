# Focused independent backend and AI audit

Historical audit scope: later owner-requested vacancy-state corrections and their
targeted checks are documented in [UI/UX refinement report](UI_UX_REFINEMENT_REPORT.md).
They do not constitute another independent audit or extend the original verdict.

17 December 2026 · `codex/career-workspace-ux` · baseline `b87f99b`.

**Verdict: READY WITH DOCUMENTED LIMITATIONS.** Core local backend workflows pass
after a CV consent fix. Frontend implementation can proceed against the contract.
Hosted automation, real email delivery and dependable semantic AI quality are not
certified. This is neither production readiness nor a complete security audit.

## Environment and evidence

Read the implementation/API/AI reports, backend progress/testing handoff,
architecture, backend README and PRODUCT.md; reviewed the changed runtime modules,
migration, prompts, worker workflow and existing tests. Applied the local
`code-review-excellence` skill; executed no third-party skill scripts.

Python 3.12, existing `backend/.venv/test/Scripts/python.exe`, loopback PostgreSQL
port 55439, guarded `careercards_test*` database. Tests create/drop UUID-named
schemas; live probes also used isolated schemas and removed them. Connection
configuration was inspected programmatically without printing secrets. No hosted
database was used. Existing local public-schema AI usage was read to preserve
budget constraints; subsequent probes conservatively carried prior audit usage.
Email was disabled except mocked transport acceptance. No real messages were sent.

PASS means the specified behavior executed successfully; it does not certify every
variation. PARTIAL explicitly separates executed behavior from unverified parts.

## Feature results

| Core feature | Status | Check, observed result and limits |
|---|---|---|
| Dependencies/startup/routes | PASS | `pip check`, compileall; real ASGI lifespan startup with TestClient, liveness/readiness and OpenAPI routes executed. No deployed API startup certified. |
| Database/migration 008 | PASS | Real isolated PostgreSQL: populated 007 account/preferences survive the migration runner unchanged; historical six-hour default becomes 7200 seconds, custom 10800 seconds survives; second apply retains eight migration records. No production migration performed. |
| Registration/login/session/profile | PASS | Real HTTP application requests with PostgreSQL: register, login through a fresh client, own profile reload, stale versions, logout, memory reset/account deletion and origin/auth guards. Password recovery and Google browser OAuth remain unverified. |
| Ownership/isolation | PASS | Separate sessions: CV status/delete, private feedback notes, saves, recommendations/history and search IDs remain isolated; another user's notification read returns 404. Protected reads reject anonymous clients; mutation owner comes from session in inspected code. No exhaustive race/penetration testing. |
| Structured profile/persistence | PASS | Education/professional context, skills/languages, free text, location modes, salary/experience constraints persist; new client login sees saved data. API describes available personal fields; no separate name/address model. |
| Alternative career interests | PASS | Executed CS profile with junior developer, mathematics tutor, English teacher and manager interests: all four receive potential fit, unrelated surgeon is insufficient information; explicit city violation excluded. Small lexical vocabulary is not unrestricted language understanding. |
| CV lifecycle | PASS | Real isolated PDF/DOCX subprocess parsing, encrypted storage, repeated hash reuse, replacement, delete, invalid MIME and malformed PDF. Parse failure returns explicit `status: failed`. Literal CV skill context increases ranking. No OCR or deployment-Linux parser sandbox verification. |
| External CV consent | PASS | New regression reproduced derived-CV disclosure in semantic payload. After fix, captured provider input contains neither CV context nor CV-derived match components/reasons when consent is false; local CV ranking remains available. Provider mocked for this privacy assertion. |
| Recommendation pipeline | PARTIAL | Real DB/manual/worker execution uses structured/free-text/CV/feedback context; alternative roles, unrelated vacancy, missing facts, hard violations and CV skill influence checked. Mocked semantic resume/candidate caps and provider failure verified. Live semantic output was invalid and rejected; successful live semantic classification not established. |
| General vacancy summaries | PARTIAL | Mocked worker/cache ready flow and ka/en quote validators execute. Live Georgian summary passed, retained unknown salary/experience/deadline, and ignored injected salary/mansion requests. Another live summary failed validation. English wording was fixture-validated, not live linguistically evaluated. |
| Manual search/status/persistence | PASS | Paused alerts do not block searches. Healthy empty catalog returns completed/no_results; matching catalog persists/retrieves results; stale/unassessed catalog is partial. Injected service failure returns 503 and failed search record. AI failure persists deterministic work with deferred status. |
| Saves/feedback/memory | PASS | Real DB save/dismiss/reversal/reason/notes/snapshot/idempotency and cross-account checks; feedback affects rank, persists across DB connections/client sessions, and reset reverses inference. Code limits weights and suppresses contradictory inference when explicit dimensions exist. Full process-restart and broad behavioral evaluation not performed. |
| Ingestion/dedup/update | PARTIAL | Real DB ingestion twice preserves identity, second collect reports unchanged; mocked connector flows into queued ranking/notification. Live existing connectors fetched one detail each from jobs.ge and HR.ge with HTTP 200. No live TBC/BOG/BTU check this audit; no cross-source equivalence accuracy claim. |
| Expired/unavailable listings | PARTIAL | Inspected deadline filters, scheduler expiry/stale transitions and rotating 404/410 rechecks. Fixtures verify missing dates remain unknown. Live removal/expiry transition not exercised. |
| Scheduler/durable worker | PASS | Two scheduler executions create six collection jobs without duplicates; default interval is 7200 seconds and next fetch advances accordingly. Direct collection→rank handler→notification works without browser. Existing real-DB lease recovery/dedup tests pass. Hosted uptime/activation unconfirmed. |
| Immediate notifications | PASS | Real DB background processing creates one due inbox notification; repeated selection creates none; base-only listing creates none even with threshold zero. Existing opt-out/reschedule checks pass. Delivery follows worker/discovery passes. |
| Daily notifications/channels | PASS | Real DB + controlled due timestamps: two daily matches produce one mocked provider call and two accepted rows; retry does not resend. Saved local time/timezone, instant/daily distinction, inbox disabled/email enabled, verification requirement, pause cancellation and old-job due-time checks execute. DST/races deferred. |
| Email transport/delivery | PARTIAL | Queued→sending→accepted exercised with mocked sender; acceptance is not inbox delivery. Verification challenge consumption and replay rejection execute with a synthetic token. No SMTP/Gmail connection, actual verification email or real user destination exercised; Google login not walked. |
| Focused security/AI injection | PARTIAL | Ownership, CSRF/auth, file bounds, parameterized SQL paths, sanitization and bounded model calls reviewed. Unsupported injected output fails quote validation in fixtures; one live Georgian injection summary behaved correctly. Quote existence does not prove entailment; full injection resistance not established. |

## Confirmed defects and corrections

**Critical — CV consent boundary:** `ai_context` omitted CV text/facts when external
CV consent was false, but `deterministic_match` still contained CV-derived reasons,
components and scores. The entire match was sent to Gemini. The new regression
failed before the fix with `cv_mentions` in provider input. Semantic requests now
recompute their deterministic input using a snapshot with no CV text/facts unless
CV AI consent is enabled. Owner-local ranking still uses the original context.
No prior real-user disclosure was investigated or established by this audit.

**Test fixture drift:** three old notification tests completed an empty profile,
set a zero threshold and expected a base-only listing to trigger an alert.
The positive-fit rule correctly prevented selection. Their fixtures now explicitly
select Law, matching their Law vacancy; delivery assertions remain. A new test
preserves the no-generic-alert behavior. This was a test defect, not a reason to
weaken matching rules.

**Live AI reliability limitation:** one semantic and one summary response failed
validation. A later Georgian summary passed unchanged. Invalid outputs were not
published as successful recommendations/summaries. The earlier rejection causes
were not retained by the privacy-safe runtime, so no cause is invented. Treat
semantic enrichment as optional and expose pending/deferred/failed states.

No other confirmed critical/major runtime defect remained after this focused review.

## Executed checks

- Existing consolidated suite: **50 tests, 47 passed, 3 fixture failures** before
  corrections. Two earlier setup attempts used unavailable local roles and produced
  connection errors; they are not application failures or passes.
- New focused pre-fix suite: **7 tests, 6 passed, 1 consent regression failed**.
- Final consolidated suite: **59 tests passed in 104.422 seconds**, including nine
  independent audit tests, CV parsing and semantic checkpoint tests, historical
  course/metrics/outbox checks and corrected notification fixtures.
- After adding stale-version/origin/logout and verification-token replay assertions
  to those audit tests, the affected **9 tests passed again in 22.918 seconds**.
- `python -m pip check`: no broken requirements. `compileall -q app scripts tests`
  and `git diff --check`: successful.
- Live network: one listing each through existing robots/host-checked jobs.ge and
  HR.ge connectors. jobs.ge's missing year remained review-only; HR.ge normalized
  its structured date. No production ingest or worker was invoked.
- Live AI: three provider responses (semantic invalid, summary invalid, Georgian
  summary valid). One additional attempt failed under restricted network; two
  summary attempts deferred locally at rate limiting without provider calls.
  Final successful response used 792 reported tokens. No expensive retry campaign.
- No real email, frontend browser, deployed worker, load test or extensive AI corpus.

Reproduce from `backend/` with a verified disposable loopback `TEST_DATABASE_URL`:
`.venv/test/Scripts/python.exe -m unittest discover -s tests -v`.
The harness enforces loopback and `careercards_test*` before schema mutations.
Execution logs/probe scripts are ignored artifacts under `backend/.venv/`;
permanent regression tests and this report provide reviewable evidence.

## Frontend handoff and external requirements

Use `docs/API_CONTRACT.md` for raw CV transport/status, versioned profile saves,
manual search states, separately fetched summaries, feedback and notification
settings. Handle `status: failed` even on HTTP 200 CV uploads; no-results is not a
service error. Quote-backed AI text remains fallible; show original vacancy/source.
Wire independent AI/CV consent, verification and channel settings. Verify proxy
file-size/time limits before shipping the CV UI. No frontend files changed.

Before hosted operation: inspect/apply 008 on the intended target, share a stable
encryption key between API/worker, configure available Gemini quota/free-tier model,
configure a verified sender/authorized recipient, and supervise the worker loop.
No hosting change or paid service is required by the local fix.

`.github/workflows/opportunity-worker.yml` has **schedule and workflow_dispatch**
triggers only, no push/pull_request trigger and no deployment step. Its hourly
minute-23 job is gated by `OPPORTUNITY_WORKER_ENABLED == 'true'`. A push to this
feature branch cannot directly trigger this worker via this file. If merged to an
active default branch, later scheduled runs may touch the configured database
when enabled. Remote variables/secrets/default-branch state were not inspected.
Other hosting providers' Git push deployment hooks were not verified. No workflow,
commit, push, merge, production migration or deployment was performed.

Deferred: broader Georgian/English semantics and quoted-but-unsupported claims;
nuanced free-text constraints (use structured constraints for reliable enforcement);
Linux parser resource behavior; real OAuth/email walks; source removal/cross-source
identity variations; DST gaps/folds, concurrent delete/consent/send races; capacity
and starvation under growth. These do not certify production safety.

Modified files: `backend/app/recommendations.py`,
`backend/tests/test_focused_audit.py`, `backend/tests/test_platform.py`,
`backend/tests/test_workspace.py`, `backend/README.md`, `docs/API_CONTRACT.md`,
`docs/AI_SYSTEM.md`, `docs/FOCUSED_BACKEND_AUDIT.md`. Original untracked local skill,
workspace and configuration files were preserved. Changes remain uncommitted.
