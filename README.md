
# Prometheus — CareerCards

**Problem:** Students in Kutaisi lose time and miss suitable internships/entry-level jobs because relevant posts are scattered and mixed with irrelevant ones.

**Team:** Mate Gvetadze (@mategvetadze) · Ani Purtskhvanidze (@ANANKE231) · Archil Sanikidze (@Archi-lee-Sun) · Saba Tabukashvili (@tabukashvilisaba)

| Link | Status |
|---|---|
| Prototype v1 | [Open clickable prototype preview](https://htmlpreview.github.io/?https://github.com/mategvetadze/Development-course-project/blob/main/02-design/prototype/index.html) · **verify it actually works on a phone**; replace with deployed `/prototype/index.html` when available |
| Live product | [Railway deployment URL](https://development-course-project-production.up.railway.app/) (student) · [Admin](https://development-course-project-production.up.railway.app/admin) — **listed in repo, but production phone test not verified** |
| Analytics dashboard (PostHog) | **PENDING** — MG: insert shareable three-insight dashboard URL, verified in a logged-out browser |
| GitHub Projects board | **PENDING** — add the actual four-column board link (next / doing / review / done) |
| 12-month model | https://docs.google.com/spreadsheets/d/1CVLShvWeG_G3IxJlVKXPJFQtDuB0y7o60hywDkLHQ_A/edit?usp=sharing |
| Pitch deck | coming Week 13 |
| One-pager | coming Week 15 |

## Expanded student application ? 12 December 2026

Implemented on `codex/careercards-student-product`: Georgian responsive Next.js workspace, accounts/preferences, ranked source-backed feed, saved/history, reversible feedback, inbox/email, curator provenance review, safe connectors and durable worker. Stakeholder scope expansion is recorded in DECISIONS.md; this is not new research validation.

Canonical expanded UI: Next.js `/`; anonymous weekly journey: `/?view=cards` (shared `?src=friend` links still work); curator: `/admin`; data notice: `/privacy`. The listed Railway URL was observed serving the supported **Jinja legacy UI**, not this new Next.js workspace. No production deployment or migration was made during implementation.

From `backend/` use the configured Python environment: `python -m scripts.migrate` (inspection), then `python -m scripts.migrate --apply --expect-database YOUR_VERIFIED_DATABASE_NAME`; run `python -m uvicorn app.main:app --reload --port 8000 --no-access-log`. In another terminal run `python -m scripts.worker --loop`. From `app/` run `npm ci` then `npm run dev`. Do not overwrite existing ignored env files. Full Windows commands, alternate local ports, variable names, SMTP/Google setup and worker limits are in [backend setup](backend/README.md) and [frontend setup](app/README.md).

Observed implementation checks and remaining work are in [testing handoff](docs/testing-handoff.md). The separate runtime prompt-design handoff is [ready to paste](docs/prompts/runtime-handoff.txt); expert review remains pending. Prepared six-hour GitHub worker scheduling is opt-in and inactive; no continuous uptime is claimed. Local tests, real public-source fetches, Gemini calls and accepted SMTP test do **not** pass the production course gate below.

## Current Lab 7 gate

**Not yet verified.** The repo contains a Next.js UI in `app/` (AP frontend), a FastAPI service in `backend/` (MG backend), Neon PostgreSQL schema/migrations, and PostHog instrumentation. A source file or local test is **not** a passed production rung.

Obtain, in order:

1. Phone-accessible HTTPS URL.
2. Completed five-card journey.
3. Production PostHog north-star event.
4. Equal PostHog/Neon counts.
5. Public dashboard link.

Record the real evidence in `03-build/analytics/event-schema.md` and `03-build/sprints/sprint-2.md`. No production numbers have been fabricated.

**Local check (AP, 25 Nov 2026):** The Next.js page opened and the FastAPI `/health` returned `{"ok":true,"service":"careercards-backend"}`, but `/health/ready` and `/api/sets/latest` reported the database or required migrations unavailable.

These local tests do not verify the Railway deployment.ფ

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
must be confirmed before final milestone submission.