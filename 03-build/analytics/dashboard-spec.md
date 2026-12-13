# CareerCards course dashboard - exact configuration

Prepared 13 December 2026. No PostHog dashboard/query session or public sharing URL has been supplied. The configured project ingestion key can send events; it does not authorize querying or creating dashboards. This document is a ready configuration, not a claimed live dashboard or replacement for its share link.

Create a blank dashboard named **CareerCards - student value and journey**, in the existing EU project. Use Asia/Tbilisi and an explicitly recorded common reporting window. On every insight apply event-property filters `environment = production` and boolean `is_internal = false`; exclude the same known internal IDs as the DB reconciliation, privately. Never publish those IDs or keys.

| Tile | Exact settings | Decision it informs |
|---|---|---|
| North star | Trends; event `student_completes_card_set`; additional `qualifies = true`; **unique users**, weekly; last four complete weeks for a trend, or the exact audit window for reconciliation | If real qualifying students do not grow, inspect distribution and abandonment rather than pageviews |
| Student journey | Funnels; one student's `student_opens_card_set` → `student_views_card` → `student_decides_card` → `student_completes_card_set`; 7-day conversion window; same production/internal filters | Identify where the same student stops; verify the five saved choices independently at completion |
| Retention | Start and return event both `student_completes_card_set`, each `qualifies = true`; unique users, weekly cohorts/return periods; same filters | See whether a new weekly set produces another useful decision journey |

The curator is a different actor: do not prepend `curator_publishes_card_set` to the student funnel. A funnel's decide step means at least one decision, not five; the completion event and DB guarantee establish five. A weekly retention cohort cannot prove paid subscription renewal. Empty retention with no eligible returning cohort is valid evidence, not an excuse to fabricate activity.

The current DB has only development completions. Keep them out of all three production tiles. Outbox acknowledgement alone cannot fill a PostHog count. If Activity has events but a tile is empty, inspect exact names, range, property types and filters before broadening the production definition.

## Sharing and acceptance record

1. A project member saves all three insights to the dashboard and enables public sharing, if permitted by the project settings/plan.
2. Open the actual generated share URL in a logged-out/private window. Confirm all tiles load with the intended filters and no private contact data.
3. Verify at least one eligible event actually comes from a non-team person. A fresh internal test is not that evidence; keep the internal marker consistent.
4. Record dashboard URL/observer/time, the exact Activity event/property evidence and the paired DB/PostHog window/counts. Then replace README's missing-dashboard status with the real URL. No placeholder URL is provided here.

Current result: **not performed without dashboard/query access**. The independent mobile-data walk is also outstanding. Existing teammate responsibility: MG creates, AS reviews; this is not a claim they have done it.

Configuration references: [lecturer three-tile guide](../../../docs/course-requirements.md), [PostHog dashboards](https://posthog.com/docs/product-analytics/dashboards), [Trends](https://posthog.com/docs/product-analytics/trends/overview), [Retention](https://posthog.com/docs/product-analytics/retention). The lecturer source is read-only; the course requirements ledger identifies its exact local paths.
