# SLO sheet

One promise. Not a list.

| | |
|---|---|
| **The promise, in our user's words** | "Deciding on this week's openings takes a few minutes, not the hour my last search took." Log 08: the last search "took about an hour rather than the intended ten minutes". Log 10: "I check five places and waste a lot of time." |
| **Indicator (how we measure it)** | `ms_total` on the event `student_completes_card_set` (03-build/analytics/event-schema.md). Read in a PostHog Trends insight with `environment = production`, `is_internal = false`: completions with numeric `ms_total` ≤ 300000 (and ≥ 0), divided by all completions, including missing/invalid timing as a failure. Cross-check: `card_set_completions` via `backend/scripts/reconcile.py`, same half-open window. |
| **Target and window** | 90 percent of real completions within 5 minutes (300,000 ms), over any 28 days |
| **Error budget** | 1 in 10 completions may take longer than 5 minutes in a 28-day window |
| **What we do when the budget is spent** | The next sprint shortens the card (fewer fields, or a clearer order) before any new story. MG decides, because MG owns the student page. |
| **Today, with honest numbers** | 0 confirmed real completions in the documented experiment through 2 Dec: 2 links delivered and 2 opened, none finished all five (03-build/experiments/experiment1.md). An earlier version of this sheet said 4 completions; no file in the repo supports that, so it is withdrawn. No verified newer paired production counts are available. The documented denominator is 0, the numerator is 0, and attainment is N/A (not 0% and not 100%). The method is set; the claim waits for volume. Development and test completions are not production samples. |
| **Known risk** | Timing now comes from database timestamps (session start and completion, per-student-set serialization), so it no longer depends on the browser. The remaining risk: `ms_total` includes time away before the fifth choice, so a student who leaves the tab open and returns counts as slow though the card was not the problem. Second risk: all six events are still `Live: pending` in the event schema until a teammate sees them in PostHog Activity after a phone walk on the production URL. |

## Notes on the implementation (12 December 2026)

- The 90% / 5-minute target is unchanged and **not verified**. Duplicate retries cannot create a second completion.
- `/health` is liveness; `/health/ready` checks the schema and reports worker heartbeat separately. A healthy API can have a stale worker or a blocked source.
- Source refresh defaults to every six hours. No minute-level discovery is promised. Email acceptance is not inbox delivery.
- Local test evidence is in `docs/testing-handoff.md`. It is not a production measurement.

## Measurement procedure (source-checked, production measurement still pending)

Use a rolling 28-day half-open window `[start, end)` in the same timezone on PostHog and Neon, filtering production / non-internal. The SLO measures completion **events**, not distinct students, and does not filter the denominator by `qualifies`. If it did, the result would be tautologically 100%.

In PostHog Trends: series A = all `student_completes_card_set` events after filters; series B = the same event with `ms_total >= 0` and `ms_total <= 300000`; formula = 100 × B/A. For an independent count, use the stored `card_set_completions` values:

```sql
select count(*) as total,
       count(*) filter (where ms_total between 0 and 300000) as within_five_minutes,
       round(100.0 * count(*) filter (where ms_total between 0 and 300000)
             / nullif(count(*), 0), 2) as percent_within_target
from card_set_completions
where environment = 'production' and is_internal = false
  and completed_at >= now() - interval '28 days'
  and completed_at < now();
```

For parity, also exclude the same known internal anonymous IDs in both systems. `null` is the correct percentage for an empty denominator. This query is provided for execution against Neon by the team; no production result is claimed here. Report actual numerator/denominator and window, not only a percentage. The SLO says nothing about people who never finish; track abandonment separately using session starts versus completion.

## Executed read-only measurement ? 13 December 2026

The matching live Neon database was queried in a read-only transaction. Evidence: [dated aggregate observation](../analytics/production-observation-2026-12-13.json). This upgrades the earlier unexecuted query plan to an actual DB observation; it does not claim a PostHog or mobile verification.

Window: **[2026-11-15T21:26:24.352898+04:00, 2026-12-13T21:26:24.352898+04:00)**, Asia/Tbilisi. Filters: `environment='production'`, `is_internal=false`. Denominator: **0**; within five minutes: **0**; attainment: **N/A (empty denominator)**. Qualifying distinct students in that same window: **0**.

All-time diagnostic, kept outside the SLO: 3 completions exist, all environment=development, is_internal=false. Each qualifies by stored timing (range 51,332?137,945 ms), but none may enter the production numerator or denominator. These IDs are not independently classified as real external users. Do not relabel old rows as production or claim that three tests passed the real-user SLO.

The all-time analytics outbox has 19 acknowledged development rows: publish 1, decision 15, completion 3. Provider acknowledgement is not a query of PostHog, nor does it prove the required browser events fired. The exact PostHog window/filters and dashboard remain to be checked with read/query access. Keep the first mismatch/absence instead of replacing it with an expected zero.

Recovery action before the next real cohort: correct the deployed environment/internal-traffic configuration, deploy the persistent notice, verify current source detail links and have an independent phone walk observed in Activity. Then collect a new real production sample. No historical evidence or genuine user session has been manufactured to improve the indicator.
