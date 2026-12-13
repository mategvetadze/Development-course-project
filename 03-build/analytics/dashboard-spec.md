# CareerCards course dashboard - exact configuration

Updated 13 December 2026. **Public dashboard:** [open shared PostHog dashboard](https://eu.posthog.com/shared/67lJxilb-Eu69fAB1_PknYQCKFuBlw). The owner supplied this URL; the assistant opened it in a fresh Chromium context with no stored login or cookies. It displayed the title **Your starter dashboard**, project **Default project**, and dashboard tiles without a sign-in prompt. Public sharing is verified.

The observation establishes URL access, not independent non-team use or reconciliation. The displayed dashboard describes automatic pageviews/clicks/sessions and includes active users, sessions, pageviews and retention. The course-specific configuration below is the acceptance specification; do not infer that a generic dashboard or zero displayed activity proves the required student north-star filters, event properties or matched database counts. No account changes or synthetic events were made.

Create a blank dashboard named **CareerCards - student value and journey**, in the existing EU project. Use Asia/Tbilisi and an explicitly recorded common reporting window. On every insight apply event-property filters `environment = production` and boolean `is_internal = false`; exclude the same known internal IDs as the DB reconciliation, privately. Never publish those IDs or keys.

| Tile | Exact settings | Decision it informs |
|---|---|---|
| North star | Trends; event `student_completes_card_set`; additional `qualifies = true`; **unique users**, weekly; last four complete weeks for a trend, or the exact audit window for reconciliation | If real qualifying students do not grow, inspect distribution and abandonment rather than pageviews |
| Student journey | Funnels; one student's `student_opens_card_set` → `student_views_card` → `student_decides_card` → `student_completes_card_set`; 7-day conversion window; same production/internal filters | Identify where the same student stops; verify the five saved choices independently at completion |
| Retention | Start and return event both `student_completes_card_set`, each `qualifies = true`; unique users, weekly cohorts/return periods; same filters | See whether a new weekly set produces another useful decision journey |

The curator is a different actor: do not prepend `curator_publishes_card_set` to the student funnel. A funnel's decide step means at least one decision, not five; the completion event and DB guarantee establish five. A weekly retention cohort cannot prove paid subscription renewal. Empty retention with no eligible returning cohort is valid evidence, not an excuse to fabricate activity.

The earlier read-only observation on 13 December found only development completions. Keep them out of all three production tiles. Outbox acknowledgement alone cannot fill a PostHog count. If Activity has events but a tile is empty, inspect exact names, range, property types and filters before broadening the production definition.

## Sharing and acceptance record

1. A project member saves all three insights to the dashboard and enables public sharing, if permitted by the project settings/plan.
2. Open the actual generated share URL in a logged-out/private window. Confirm all tiles load with the intended filters and no private contact data.
3. Verify at least one eligible event actually comes from a non-team person. A fresh internal test is not that evidence; keep the internal marker consistent.
4. Record dashboard URL/observer/time, the exact Activity event/property evidence and the paired DB/PostHog window/counts. The actual public URL is now linked from README; retain separate evidence for course-specific events and count reconciliation.

Current result: **public share link supplied and independently opened without login**. The physical mobile-data walk, course-specific event/property verification, independent non-team evidence and paired DB/PostHog counts remain separate acceptance checks. Existing teammate responsibility: MG configures, AS reviews; the assistant browser observation is attributed to the assistant.

Configuration references: [lecturer three-tile guide](../../docs/course-requirements.md), [PostHog dashboards](https://posthog.com/docs/product-analytics/dashboards), [Trends](https://posthog.com/docs/product-analytics/trends/overview), [Retention](https://posthog.com/docs/product-analytics/retention). The lecturer source is read-only; the course requirements ledger identifies its exact local paths.
