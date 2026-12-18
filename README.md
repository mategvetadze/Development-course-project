
# Prometheus — CareerCards

**Problem:** Students in Kutaisi lose time and miss suitable internships/entry-level jobs because relevant posts are scattered and mixed with irrelevant ones.

**Team:** Mate Gvetadze (@mategvetadze) · Ani Purtskhvanidze (@ANANKE231) · Archil Sanikidze (@Archi-lee-Sun) · Saba Tabukashvili (@tabukashvilisaba)

| Link | Status |
|---|---|
| Prototype v1 | [Clickable historical prototype](https://htmlpreview.github.io/?https://github.com/mategvetadze/Development-course-project/blob/main/02-design/prototype/index.html); three documented real participant sessions remain open |
| Live product | [Georgian CareerCards workspace](https://devoted-education-production-abcb7661.up.railway.app/) / [five-card journey](https://devoted-education-production-abcb7661.up.railway.app/?view=cards) / [privacy](https://devoted-education-production-abcb7661.up.railway.app/privacy). Original [backend URL](https://development-course-project-production.up.railway.app/) redirects to the workspace; public HTTP access verified 13 December |
| Analytics dashboard | [Public PostHog dashboard](https://eu.posthog.com/shared/67lJxilb-Eu69fAB1_PknYQCKFuBlw), opened without login in a fresh browser context on 13 December. [Course configuration and evidence scope](03-build/analytics/dashboard-spec.md) |
| Sprint board | Required next / doing / review / done workflow is documented; actual GitHub Projects board URL is not supplied |
| 12-month model | [Editable Excel workbook](04-gtm/financials/model-12-month.xlsx) / [CSV export](04-gtm/financials/model-12-month.csv) / [assumptions and sensitivity](04-gtm/financials/unit-economics.md). Owner must import and share an editable CareerCards Google Sheet; prior linked sheet was a different course example |
| Pitch deck | [Pitch deck v1, Google Slides](https://docs.google.com/presentation/d/1TTa_u3zvY5JIIv4jG7T9uVCZsszbTzDM/edit?usp=sharing) · [PDF](05-fundraising/pitch-deck-v1.pdf) |
| Course evidence | [Labs 1-10 requirement ledger](docs/course-requirements.md) / [M2 audited status](03-build/MILESTONE-2-AUDIT.md) / [individual submissions](docs/individual-submission-evidence.md) |

**Earlier 13 December evidence correction:** The supplied Neon database matches the live latest set, but all three saved completions are marked development. The production/non-internal SLO denominator is zero (N/A), not proof of real-user success. Two cards are expired and all five source links are generic board indexes; see [exact content review](03-build/content-review-2026-12-13.md) and [read-only observation](03-build/analytics/production-observation-2026-12-13.json). Those observations refer to the earlier legacy deployment and are retained with their timestamp. A later read-only check verified the deployed persistent consent at /?legacy=1, the new Georgian frontend redirect, and its public privacy page. The shared dashboard opens without login; physical mobile-data and production event/count evidence remain separate. ZA-KIU repository access was verified (GitHub HTTP 204).

Pitch/one-pager future weeks are outside the available Labs 1-10 scope. Actual human calibration, personal coursework and submission receipts remain explicit in the evidence ledger.

## Expanded student application - 12 December 2026

**17 December backend/AI phase (source only):** additive migration 008, private
optional CV, persistent career text, versioned catalog recommendations, structured
ka/en summaries, richer feedback and configurable two-hour discovery/delivery are
implemented behind APIs. Frontend components and production infrastructure were
not changed. Start with [API contract](docs/API_CONTRACT.md),
[backend setup](backend/README.md), [AI architecture](docs/AI_SYSTEM.md) and
[implementation/audit report](docs/IMPLEMENTATION_REPORT.md). Live AI/email and
supervised scheduler configuration remain deployment dependencies.

Implemented on `codex/careercards-student-product`: Georgian responsive Next.js workspace, accounts/preferences, ranked source-backed feed, saved/history, reversible feedback, inbox/email, curator provenance review, safe connectors and durable worker. Stakeholder scope expansion is recorded in DECISIONS.md; this is not new research validation.

Canonical expanded UI: Next.js `/`; anonymous weekly journey: `/?view=cards` (shared `?src=friend` links still work); curator: `/admin`; data notice: `/privacy`. During the 12 December implementation the listed Railway URL served the supported Jinja UI and no production deployment was made by that implementation task. The 13 December follow-up now observes a redirect to the deployed Georgian Next.js workspace; legacy pages remain available with ?legacy=1. Hosting changes were separate team work.

From `backend/` use the configured Python environment: `python -m scripts.migrate` (inspection), then `python -m scripts.migrate --apply --expect-database YOUR_VERIFIED_DATABASE_NAME`; run `python -m uvicorn app.main:app --reload --port 8000 --no-access-log`. In another terminal run `python -m scripts.worker --loop`. From `app/` run `npm ci` then `npm run dev`. Do not overwrite existing ignored env files. Full Windows commands, alternate local ports, variable names, SMTP/Google setup and worker limits are in [backend setup](backend/README.md) and [frontend setup](app/README.md).

Observed implementation checks and remaining work are in [testing handoff](docs/testing-handoff.md). The separate runtime prompt-design handoff is [ready to paste](docs/prompts/runtime-handoff.txt); expert review remains pending. Prepared six-hour GitHub worker scheduling is opt-in and inactive; no continuous uptime is claimed. Local tests, real public-source fetches, Gemini calls and accepted SMTP test do **not** pass the production course gate below.

## Current Lab 7 gate

**Production gate remains open.** Desktop HTTP availability and database readiness were observed on 13 December; this does not replace the physical phone test. The repo contains a Next.js UI in `app/` (AP frontend), a FastAPI service in `backend/` (MG backend), Neon PostgreSQL schema/migrations, and PostHog instrumentation. A source file or local test is **not** a passed production rung.

Obtain, in order:

1. Phone-accessible HTTPS URL.
2. Completed five-card journey.
3. Production PostHog north-star event.
4. Equal PostHog/Neon counts.
5. Public dashboard link: now supplied and opened without login; verify the course-specific tiles and real non-team data separately.

AS personal files are already committed: [HW1](members/Archi-lee-Sun/hw1.md), [HW2](members/Archi-lee-Sun/hw2.md), [journal and submission index](members/Archi-lee-Sun/README.md). Lab 9 M2 is a team submission; individual LMS receipts remain each member's responsibility.

Record the real evidence in `03-build/analytics/event-schema.md` and `03-build/sprints/sprint-2.md`. No production numbers have been fabricated.

**Local check (AP, 25 Nov 2026):** The Next.js page opened and the FastAPI `/health` returned `{"ok":true,"service":"careercards-backend"}`, but `/health/ready` and `/api/sets/latest` reported the database or required migrations unavailable.

These local tests do not verify the Railway deployment.

**North star:** Number of students who complete apply-or-skip decisions for all five job cards within five minutes, per week. Event: `student_completes_card_set` (`qualifies = true`, distinct anonymous students, production and non-internal traffic).

**Research catch-up:** At least three non-course ICP usability sessions must be logged in `02-design/user-testing/usability-findings.md`; the file currently reports **zero documented sessions**. AP reported testing took place but supplied no session timings or observations.

The five sample listings in `02-design/prototype/script.js` must be replaced with **verified real posts** before claiming they were used for the frozen research test.

## Run and deploy

Read [frontend setup](app/README.md), [backend setup](backend/README.md), [MVP architecture](03-build/architecture/architecture.md) and [Sprint 2 gate checklist](03-build/sprints/sprint-2.md).

Never commit `.env` files or real credentials. The internal admin form is `/admin`; do not send an admin token in a URL.

## Milestone 2 — Quality Audit

| Deliverable | Evidence |
|---|---|
| Milestone 2 checklist | [Quality audit](03-build/MILESTONE-2-AUDIT.md) |
| AI evaluation set | [21 evaluation cases](03-build/evals/eval-set.md) |
| Evaluation results | [Run 1](03-build/evals/results/run-1.md) |
| Automated checks | [Code-check results](03-build/evals/results/run-1-code-checks.md) |
| Reliability | [SLO sheet](03-build/reliability/slo-sheet.md) |
| Privacy | [Privacy notice](07-legal/privacy-notice.md) |
| Event tracking | [Event schema](03-build/analytics/event-schema.md) |
| Product decision | [DECISIONS](DECISIONS.md) |

### Evaluation summary

- Total AI evaluation cases: 21.
- Passed all deterministic checks: 18.
- Failed deadline checks: 3.
- Reliability target: 90% within five minutes over 28 days.
- Decision: Pivot the roadmap; retain mandatory curator approval.

### Live product

https://development-course-project-production.up.railway.app/

Public desktop availability was observed on 13 December 2026.
Production mobile-data completion and PostHog verification
must be confirmed before claiming the production rubric rows passed. A tagged audit snapshot does not certify the still-open checks or submit the Teams form.







