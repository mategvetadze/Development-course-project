Wk2 · Investigate: how students in Kutaisi search for a job and why most applications go unanswered · evidence: 00-foundation/problem-pool.md (Saba, Giorgi), 00-foundation/four-filters-scorecard.md · runner-up: beginner tutors finding students · owner: AS

Wk3 · Prediction "We are wrong if students describing their job search do not raise on their own, before we mention it, either that there are too few jobs in their field or that the pay and requirements offered are unfair." verdict: killed · evidence: 01-discovery/interview-logs/01-student-management.md, 01-discovery/interview-logs/02-student-cs.md, 01-discovery/interview-logs/03-student-cs.md, 01-discovery/interview-logs/04-student-cs.md, 01-discovery/interview-logs/05-student-cs.md, 01-discovery/interview-logs/06-student-law.md, 01-discovery/interview-logs/07-student-cs.md, 01-discovery/interview-logs/08-student-business.md · owner: AS

Wk4 · Problem statement v1: Students lose time and miss opportunities because relevant job posts are scattered across many sources and mixed with irrelevant ones · evidence: 01-discovery/problem-statement.md, 01-discovery/synthesis/patterns-analysis.md · owner: ST

Wk5 · North star: Number of students who complete apply-or-skip decisions for all five job cards within five minutes, per week; rejected prototype opens (does not prove value) and job card views (does not prove decisions) · evidence: 03-build/analytics/event-schema.md, 01-discovery/interview-logs/01-student-management.md, 01-discovery/interview-logs/08-student-business.md · owner: AP

Wk6 · MVP boundary: 5-step journey (curator publishes five cards to Nino completes five apply-or-skip decisions and sees an apply list); cut scraping, sign-in, reminders, field picker, search/filters · evidence: 03-build/mvp-boundary.md, 01-discovery/problem-statement.md, interview logs 01, 06, 07, 08, 02-design/prototype-plan.md · owner: MG

Wk6 · Prototype track: B (existing clickable prototype at 02-design/prototype/index.html; under 3 sessions); run the frozen test and log 3 sessions before Week 7 · evidence: 02-design/user-testing/test-plan.md, 02-design/user-testing/usability-findings.md · owner: AS

Wk6 · Stack: FastAPI Python backend (`backend/`) + Next.js phone UI (`app/`) + Neon + PostHog; same event names as 03-build/analytics/event-schema.md · evidence: 03-build/architecture/architecture.md, backend/README.md · owner: MG

Wk7 · Gate open at rung 0: missing public URL, events in PostHog, reconcile numbers and dashboard, owners and times in sprint-2.md · evidence: 03-build/sprints/sprint-2.md · owner: AP

Wk7 · Gate status clarified: no public URL, production PostHog events, matched counts or dashboard were verifiable in the supplied repository snapshot; gate remains open at rung 0 until a phone walk confirms rung 1 · evidence: README.md, 03-build/analytics/event-schema.md, 03-build/sprints/sprint-2.md · owner: AP

Wk8 · Field-week read: state B, predicted 2 completions from real people, real 0; widest drop before the product (3 named, 0 links sent), actor: our team; links now go out as soon as a phone walk passes, Experiment 1 tests direct messages to interviewees · evidence: 03-build/analytics/break-readout.md, 03-build/sprints/sprint-2.md · owner: ST

Wk8 · AI feature: fill the card fields (students OK, experience, hours, pay, deadline) from a pasted job post, so hidden requirements in "junior" posts show on the card; the curator approves every card before it is published · evidence: 03-build/evals/eval-set.md, logs 06, 07, 08, 10, 11 · owner: ST

Wk7 · Verification update (recorded 25 Nov): Railway URL is listed in README but a production phone walk is still unverified; AP ran the Next.js UI locally, FastAPI /health succeeded, but database readiness and latest-set endpoint failed, so none of the five gate rungs can yet be marked passed · evidence: README.md, 03-build/analytics/event-schema.md, 03-build/sprints/sprint-2.md; local GET /health, /health/ready, /api/sets/latest results · owner: AP







Wk10 · Kill assumption: the business fails if fewer than 1 in 5 students who finish the five cards pay 31.99 GEL a month (at 1 in 20, LTV to CAC is 0.23 to 1; our base case is already 0.93 to 1). We will know by Friday 11 December 2026, when five students have been asked to pay the first month · evidence: 04-gtm/financials/unit-economics.md, 04-gtm/financials/model-12-month.csv · owner: ST

2026-12-12 · Stakeholder-directed scope expansion: the owner explicitly requests accounts, private profiles, search/filters, public-source collection, personalized ranking/memory, courses/hackathons selected by the student, durable background jobs and opt-in notifications. This supersedes those entries in the Wk6 cut list; it is stakeholder direction, not new interview or usability validation. Keep the anonymous five-job-card journey, manual publication, server timing and independent north-star reconciliation. No paid subscription flow is authorized by historical pricing documents. · evidence: docs/prompts/codex-implementation.txt, docs/implementation-checklist.md · implementation: Codex assistant at the owner's request; team ownership unchanged.

2026-12-12 · Implementation authority: FastAPI remains the only application backend; Next.js is the canonical expanded UI and proxies browser sessions through /service. The listed Railway production root was observed returning the existing Jinja UI, which remains supported and links to configured FRONTEND_URL. No production deployment was performed. Structured public source facts may publish under deterministic policy; ambiguous/AI extraction remains a curator-review draft, and the curated five-card set is always manually approved. · evidence: backend/app/sources.py, backend/app/routers/platform_admin.py, backend/app/routers/pages.py, docs/prompts/runtime-handoff.txt · implementation: Codex assistant.

2026-12-12 · Free runtime choice: use the owner-confirmed billing-disabled Gemini Developer API project with configurable GEMINI_MODEL and no paid fallback. Generation on gemini-2.5-flash-lite was rejected as unavailable to new users; the provider-directed gemini-3.5-flash-lite replacement is listed as free for text input/output in official pricing and passed a real structured explanation smoke request. Sender SMTP accepted one explicitly authorized test message; acceptance is not confirmed delivery. Profiles and optional email now exist, so the old privacy statement is superseded by the current notice. · evidence: https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite, backend/app/ai.py, backend/app/notifications.py, 07-legal/privacy-notice.md · implementation: Codex assistant; external quota numbers and production gate remain unverified.

Wk9 · Pivot the roadmap: keep the card filler draft-only and require curator verification of eligibility and deadlines; do not publish AI drafts until v1 passes the partial/relative-date regressions (saved run 1: 08, 20, 21 failed deadline/uncertainty, 18/21 passed all code checks). The field week dropped at distribution (3 named, 0 links sent); Experiment 1 delivered 2 links, both opened, neither finished, below the minimum 4 deliveries, so extend personal outreach and ask both where they stopped before claiming product validation. Recheck source deadlines before publication. · evidence: 03-build/analytics/break-readout.md, 03-build/experiments/experiment1.md, 03-build/evals/results/run-1.md · owner: ST
