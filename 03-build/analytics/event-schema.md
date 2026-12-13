
# Event Schema — Prometheus / CareerCards

**North star:** Number of students who complete apply-or-skip decisions for all five job cards within five minutes, per week

**North star event:** `student_completes_card_set`

**How the north star is computed from events:** PostHog **unique students** (distinct anonymous IDs) who fired `student_completes_card_set` with `qualifies = true`, `environment = production`, and `is_internal = false` in the calendar-week window.

The comparable independent database count is `north_star_students` from `backend/sql/reconcile.sql` using the same time window and filters.

An event total and a unique-student total are **not interchangeable**.

## Events

The `Live` column stays `pending` until a separate teammate observes that exact event, once, in PostHog Activity after a phone action on mobile data at the deployed URL.

| Step | Event (actor_verb_object) | Fired by | Properties (no personal details) | Owner | Live |
|---|---|---|---|---|---|
| Supply (precursor) | `curator_publishes_card_set` | Curator's Publish action; FastAPI after database write | `set_id`, `card_count`, `environment`, `is_internal` | MG | pending |
| Acquisition | `student_opens_card_set` | Student opening the five-card page; browser | `set_id`, `source` (`friend`, `groupchat`, `other`), `environment`, `is_internal` | AP | pending |
| Activation (precursor) | `student_views_card` | Student viewing at least 50% of a card; browser | `set_id`, `card_id`, `position`, `environment`, `is_internal` | AP | pending |
| Activation (session start) | `student_starts_card_set` | First successful session start; FastAPI after persistence | `set_id`, `environment`, `is_internal`; anonymous browser ID as distinct_id | MG | pending |
| Activation (precursor) | `student_decides_card` | Student making a newly saved choice; FastAPI records it | `set_id`, `card_id`, `position`, `decision`, `skip_reason`, `ms_on_card`, `environment`, `is_internal` | AP | pending |
| Activation (north star) | `student_completes_card_set` | Student finishing five distinct decisions; FastAPI after persistence | `set_id`, `apply_count`, `skip_count`, `ms_total`, `qualifies`, `completion_id`, `metric_version`, `environment`, `is_internal` | MG | pending |

Retention, referral and revenue are deliberately not instrumented in this five-card MVP. No fake events are added to fill AARRR categories.

## Rules we follow

- Event names are lowercase `actor_verb_object` and spelled identically in schema, application, PostHog and dashboard.
- Every event includes `set_id`.
- The PostHog `distinct_id` is a locally generated anonymous browser ID, not a real person's identity.
- A completion is counted once per `(set_id, anonymous_id)` by the database. We count **unique students per week** for the committed north-star sentence.
- The student receives the value; a server-recorded completion event represents the student's finished action, not a curator's action.
- The production event filter is `environment = production` AND `is_internal = false` AND, for the north star, `qualifies = true`.
- Never put names, email addresses, telephone numbers, CVs, job-application text or admin tokens in events.

## Reconcile plan (Lab 5)

**Event most likely to fail silently:** `student_decides_card`.

**How it would fail:** A student taps Apply and leaves for the original listing before the request is persisted; or the event is queued in `analytics_outbox` but not delivered to PostHog.

**The check that would catch it:** Compare the count of newly inserted `decisions` rows with PostHog `student_decides_card` events for the same set, window and internal-user exclusion.

Check pending events in `analytics_outbox`.

Independently compare the north-star distinct student count against `card_set_completions` using `backend/sql/reconcile.sql`.

**Who runs this in Week 7:** AP with MG (database access). This assignment is not proof that it was run.

---

## Implementation measurement correction — 12 December 2026

First successful session start queues `student_starts_card_set` once, separately from a browser open. Its properties are `set_id`, `environment`, `is_internal`; anonymous ID is the event distinct_id; the DB timestamp is authoritative. Clean `schema.sql` and migration 004 now agree. The six allowed names are `curator_publishes_card_set`, `student_opens_card_set`, `student_views_card`, `student_starts_card_set`, `student_decides_card`, `student_completes_card_set`. Decisions/completion queue events transactionally; duplicate requests do not queue duplicates.

**Account identity rule:** session ownership protects private data independently of measurement. An account's first linked anonymous metric ID is reused on subsequent authenticated devices; APIs return `metric_anonymous_id` to align the browser. Historical anonymous rows are never renamed/backfilled, and existing completions are not re-emitted. Multiple anonymous IDs used before linking remain a historical limitation; they cannot be claimed as verified natural persons.

| Expanded journey | Explicit measurement decision |
|---|---|
| Register/login, edit/reset/delete profile | Authenticated operational DB state only; no contact/profile text in PostHog |
| Search/category/filter/details | No new PostHog event in this pilot; no fabricated view counters |
| Save/unsave/dismiss/restore/open original/helpful/not helpful | Private `feedback_events`, idempotent UUID, action/reason, context version; excluded from five-card metric |
| Inferred memory/reset | Bounded derived state from authoritative events; reset reverses signals and increments context version |
| Inbox/read/email opt-in/pause/unsubscribe | Notification/preferences/outbox DB state; acceptance is not delivery |
| Course/hackathon registration link | `open_original` feedback only; no submitted application or north-star completion |
| Source/AI/worker/curator operations | Sanitized job/run/audit records; no private free text, contact details or provider tokens in analytics |

Autocapture, session replay and automatic exception/request capture are disabled. Event properties remain allowlisted. Session and completion timing use database clocks, including resumed visits. The north star is unchanged: distinct qualifying students, production, non-internal, identical half-open DB/PostHog windows and optional set ID. Local smoke checks establish no production counts, mobile-data walk, dashboard access or retention. The gate below remains pending.

## Gate reconcile (Lab 7)

**Production URL walked:** NOT VERIFIED — [Railway URL listed in README](https://development-course-project-production.up.railway.app/).

This is a candidate production URL, **not** evidence that someone completed the walk.

**Walked by:** PENDING — must be a teammate who did not build the north-star step (MG-owned).

**On phone with mobile data:** NOT VERIFIED.

**Window:** PENDING — identical start, end and timezone for both sources; half-open interval `[start, end)`.

| Source | Count | Window | Exactly how counted |
|---|---|---|---|
| PostHog | PENDING | PENDING | `student_completes_card_set`, **unique users**, filtered `qualifies = true`, `environment = production`, `is_internal = false`, same `set_id` if limiting the DB query to one set, same timestamp window |
| Neon database | PENDING | PENDING | `north_star_students` from `backend/sql/reconcile.sql` or the parameterized command below; `environment = production`, exclude internal users, same set/time window |

Run from `backend/` after configuring `DATABASE_URL` and installing `requirements.txt`:

```bash
python -m scripts.reconcile --from 2026-11-16T00:00:00+04:00 --to 2026-11-23T00:00:00+04:00 --environment production
```

The dates above are **illustrative query parameters, not claimed measurement dates**.

Replace them with the exact chosen window, and use `--set-id <actual-set-uuid>` on both sources if reconciling one set.

The command returns `completion_events`, `qualifying_completion_events` and `north_star_students`.

Only `north_star_students` matches the North Star wording.

`backend/sql/schema.sql` already persists completion start, finish, `ms_total` and `qualifies`; there is no need to invent a new table.

See `backend/sql/migrations/001_*`, `002_*`, `003_*` when upgrading an existing database instead of initializing an empty one.

**Match:** PENDING — enter `yes` only after recording equal, verified counts.

**If no, first and after fix:** NOT MEASURED — when checked, retain original numbers, explain gap, link fix commit, append corrected numbers; never overwrite a mismatch.

**Silent failure predicted in Lab 5:** Apply navigation may outpace persistence or analytics delivery.

**Did it happen?** PENDING — compare actual decision rows, outbox diagnostics and PostHog activity.

**Internal filter set in PostHog:** PENDING — use exact filters `environment = production` and `is_internal = false` for every relevant insight.

Set the team's real `cc_anon` values in the backend's `INTERNAL_ANONYMOUS_IDS` before internal tests; do not publish raw IDs in this document.

**Checked by:** PENDING — AP checks browser events with another teammate; MG verifies backend and database counts.

**Events still not Live:** All six until production phone walks and Activity evidence are captured. Assigned owners are in the Events table.

**Local diagnostic (AP, 25 Nov 2026):** `/health` succeeded, but `/health/ready` returned `Database or required migrations unavailable` and `/api/sets/latest` returned `Database unavailable; please try again`.

This does not establish any production count.

MG must verify the configured Neon connection and migrations; AP can then retry the five-card phone journey.


## Lab 9 QA status — 13 December 2026

The README Railway URL was opened in a desktop Chrome browser during this audit. The page returned the student view with five Apply/Skip cards and the text "Anonymous decisions only. No names or contact details." This independently confirms public reachability and the displayed consent/information line. It does **not** confirm a mobile-data walk, a newly persisted production completion or PostHog delivery. No choices were submitted by the auditor (to avoid contaminating the real-user metric). The historical field-week note reports ST's 24 Nov phone completion; no mobile-data or Activity capture accompanies that report.

Source review found all six event names in the schema and implementation: browser open/view in `app/components/StudentCardSet.tsx`, server start/decide/complete in `backend/app/routers/decide.py`, publish in `backend/app/routers/publish.py`. Source evidence is not PostHog evidence; every Live status therefore remains pending. The browser property allowlist is in `app/lib/posting-client.ts`. Its source normalizer maps `instagram` to `other`, so the experiment's Instagram-tagged URLs cannot be used as a distinct PostHog channel yet. Use the manually recorded channel until a verified instrumentation change is deployed.


## Actual gate observation - 13 December 2026

Observed production URL: https://development-course-project-production.up.railway.app/. HTTP root, health, readiness and latest-set all returned 200; five cards are present in the public API. This is a desktop HTTP/read-only SQL observation by the Codex assistant, not a teammate's phone on mobile data. The matching live set was confirmed without exporting anonymous IDs.

[Machine-readable evidence](production-observation-2026-12-13.json): Neon has 15 decisions, 11 sessions and 3 completions, all completion environments development. Outbox has 19 acknowledged development rows (publish 1, decisions 15, completions 3). No browser open/view or session-start record appears in that server outbox; browser events need separate Activity evidence. A delivered outbox row is not proof of query visibility or real non-team use.

| Source | Qualifying distinct-student count | Identical half-open window | Method |
|---|---:|---|---|
| Neon DB | 0 | [2026-11-15T21:26:24.352898+04:00, 2026-12-13T21:26:24.352898+04:00) | read-only card_set_completions; qualifies=true, environment=production, is_internal=false |
| PostHog | not observed | same window reserved for comparison | no authorized query/export or public dashboard available |

**Match:** not established; never fill PostHog with expected zero. **Live:** all six remain pending until the specified independent phone/Activity observation. Current deployment labels completion/outbox rows development and its Jinja path differs from the instrumented Next.js workspace. Correct deployment/configuration and measure new traffic; do not reclassify existing tests as real production users.

Next exact actions, before claiming the gate: independently walk the public journey on mobile data; second observer records each exact event and required properties in Activity; confirm production/internal filters, then run the paired count using the window above or a new jointly recorded window. Add the actual dashboard sharing URL only after a logged-out check and non-team event verification. The professor's GitHub access has separately been verified; it does not grant PostHog access.


## Shared dashboard and deployed frontend follow-up - 13 December 2026

[Public PostHog dashboard](https://eu.posthog.com/shared/67lJxilb-Eu69fAB1_PknYQCKFuBlw) supplied by the owner and opened by the assistant in a fresh logged-out Chromium context. Its visible title is Your starter dashboard. Public sharing now has direct observed evidence; [dashboard configuration/acceptance record](dashboard-spec.md) separates this from course-specific event/production/non-team verification.

The original Railway root now redirects to https://devoted-education-production-abcb7661.up.railway.app/, which returns the Georgian CareerCards workspace (HTTP 200). Its /privacy page is public and displays the data notice. Backend /health/ready returns database ready and analytics configured; the latest-set API still returns five cards. The legacy /?legacy=1 page now contains the prepared persistent consent outside the replaced client root. These observations supersede the earlier missing-URL/unpublished-consent status without rewriting the earlier timestamped evidence.

No decisions, new completion, external participant or paired count is inferred from those read-only checks. The earlier SQL window/counts above remain historical measurements; no PostHog count was copied into that table from an unrelated dashboard range. Physical mobile-data and exact event/property evidence must still be recorded before marking all six events Live. The existing m2-quality snapshot remains unchanged; this is a later evidence update on main.
