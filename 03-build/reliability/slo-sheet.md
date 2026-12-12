# SLO sheet

## Implementation correction — 12 December 2026

The historical browser-timing risk below is superseded: session start and completion use database timestamps under per-student-set serialization. `ms_total` includes time away before the fifth persisted choice. Duplicate retries cannot create another completion. Compare `card_set_completions` / `scripts.reconcile` to PostHog using identical half-open windows, set, production and internal filters.

The 90% / 28-day target below is unchanged and **not verified here**. The historical four-completions claim was not independently reconciled; obtain its underlying records before reporting it. Development/test completions are not production SLO samples.

Expanded observable indicators: source last-success/next-fetch/status, job state/lease/attempts, scheduler heartbeat, AI run usage/cooldown and email outbox state. `/health` is liveness; `/health/ready` checks platform schema and separately reports actual worker heartbeat. A healthy API can have a stale worker or blocked source.

Default source interval is six hours and local scheduler scan five minutes. Prepared opt-in GitHub scheduling is six-hourly and can be late or dropped. No continuously available free host or minute-level discovery is promised. Partial scans retain data, unknown deadlines stay unknown, quota defers AI while deterministic matching works. Email acceptance is not inbox delivery; uncertain attempts require review without automatic resend.

Actual local evidence is in `docs/testing-handoff.md`. Separate testing must add 20+ AI cases, code checks and calibrated human judging, failures, and actual production SLO measurements. No implementation smoke result satisfies that course rubric.

## Historical course target and attributed observations

| | |
|---|---|
| **The promise, in our user's words** | "Deciding on this week's openings takes a few minutes, not the hour my last search took." Log 08: the last search "took about an hour rather than the intended ten minutes". Log 10: "I check five places and waste a lot of time." |
| **Indicator (how we measure it)** | ms_total on the event student_completes_card_set (03-build/analytics/event-schema.md), read in a PostHog Trends insight with the internal-user filter on: count of completions with ms_total ≤ 300000, divided by all completions |
| **Target and window** | 90 percent of real completions within 5 minutes (300,000 ms), over any 28 days |
| **Error budget** | 1 in 10 completions may take longer than 5 minutes in a 28-day window |
| **What we do when the budget is spent** | The next sprint shortens the card (fewer fields, or a clearer order) before any new story. MG decides, because MG owns the student page. |
| **Today, with honest numbers** | 4 real completions, 24 Nov to 2 Dec 2026 (03-build/experiments/experiment-1.md). Their ms_total values have not yet been read from PostHog; MG reads them before Lab 11. Four measurements are far too few to claim 90 percent of anything. The method is set; the claim waits for volume. |
| **Known risk** | ms_total is sent by the browser. If the live student page served from backend/ does not send it, the property is empty and this SLO cannot be read: MG checks that the four completion events carry a number. Also: a student who leaves the tab open and comes back later counts as slow, though the card was not the problem. |
