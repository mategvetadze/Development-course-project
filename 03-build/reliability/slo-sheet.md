# SLO sheet

One promise. Not a list.

| | |
|---|---|
| **The promise, in our user's words** | "Deciding on this week's openings takes a few minutes, not the hour my last search took." Log 08: the last search "took about an hour rather than the intended ten minutes". Log 10: "I check five places and waste a lot of time." |
| **Indicator (how we measure it)** | `ms_total` on the event `student_completes_card_set` (03-build/analytics/event-schema.md). Read in a PostHog Trends insight with `environment = production`, `is_internal = false`: completions with `ms_total` ≤ 300000, divided by all completions. Cross-check: `card_set_completions` via `backend/scripts/reconcile.py`, same half-open window. |
| **Target and window** | 90 percent of real completions within 5 minutes (300,000 ms), over any 28 days |
| **Error budget** | 1 in 10 completions may take longer than 5 minutes in a 28-day window |
| **What we do when the budget is spent** | The next sprint shortens the card (fewer fields, or a clearer order) before any new story. MG decides, because MG owns the student page. |
| **Today, with honest numbers** | 1 real completion on record: T3, finished all five cards on 25 Nov (03-build/experiments/experiment1.md, run log). Its `ms_total` has not yet been read from PostHog or the database. An earlier version of this sheet said 4 completions; no file in the repo supports that, so it is withdrawn. One measurement is far too few to claim 90 percent of anything. The method is set; the claim waits for volume. Development and test completions are not production samples. |
| **Known risk** | Timing now comes from database timestamps (session start and completion, per-student-set serialization), so it no longer depends on the browser. The remaining risk: `ms_total` includes time away before the fifth choice, so a student who leaves the tab open and returns counts as slow though the card was not the problem. Second risk: all five events are still `Live: pending` in the event schema until a teammate sees them in PostHog Activity after a phone walk on the production URL. |

## Notes on the implementation (12 December 2026)

- The 90% / 5-minute target is unchanged and **not verified**. Duplicate retries cannot create a second completion.
- `/health` is liveness; `/health/ready` checks the schema and reports worker heartbeat separately. A healthy API can have a stale worker or a blocked source.
- Source refresh defaults to every six hours. No minute-level discovery is promised. Email acceptance is not inbox delivery.
- Local test evidence is in `docs/testing-handoff.md`. It is not a production measurement.