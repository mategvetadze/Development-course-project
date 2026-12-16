# CareerCards workspace redesign — 16 December 2026

## Problem and selected direction

The previous workspace combined profile editing, account controls, notification preferences and the inbox in one long settings flow. Selection and saved-state feedback were difficult to distinguish. The feed loaded a public list without a clearly separated saved-profile search. Daily email scheduling did not also delay inbox visibility. Most secondary surfaces were Georgian-only.

The owner chose the quiet-green code sketch: deep green navigation, warm white work area, clear primary actions and restrained borders. Georgian is the first-visit default; the user's later choice persists. The selected composition and implementation tokens are documented in [PRODUCT.md](../PRODUCT.md), [DESIGN.md](../DESIGN.md) and the development surface contract. No stock illustrations or decorative dashboard metrics were added.

## Requirement-to-implementation map

| Requested outcome | Implementation and observable behavior |
|---|---|
| Clear account status | The shell reads `/api/me`. A 401 means guest; another failure means unavailable with retry. Signed-in email, account and sign-out controls reflect the actual session. |
| Understandable selections | Visible native radios/checkboxes, full clickable labels, checked marker, border and background. Groups explain one/multiple choices. All existing profile fields remain. |
| Save and return | Draft input is separate from the last saved account. Success follows an actual server response. Reload restores persisted values; navigation warns about unsaved changes. |
| Find current matches | The primary action explicitly requests `personalized=true` with the signed-in saved profile. It reads collected active opportunities and does not start a new provider crawl. |
| Honest search states | Idle, loading, actual results, zero results and service failure have distinct content. A failed request cannot become an empty successful result. |
| Future notifications | A dedicated screen offers explicit opt-in, inbox/email channels, instant/daily/weekly cadence, advanced quiet hours/threshold/limits, save and disable. New accounts start paused. |
| Actual frequency | Migration 007 stores inbox due/cancelled timestamps. Inbox and pending email follow the chosen schedule; changes reschedule future items. Pausing cancels future pending items. |
| English and Georgian | Shared locale provider, translated account/profile/search/inbox/settings, legacy five-card controls, curator and privacy surfaces. Account email and unsubscribe use locale. Original listing facts and user-entered text remain original. |
| Responsive/accessibility | Semantic headings and navigation, labeled fields/hints/errors, keyboard focus, native dialogs, announced saves/errors, reduced motion, responsive rail and form sections. |
| Preserve existing journeys | Anonymous publish → five decisions → completion → reload, server timing, idempotency, outbox and curator source operations remain connected to the original backend. |

## Source boundaries

`StudentWorkspace` owns navigation and actual account state. `AuthPanel`, `ProfileForm`, `AccountPanel`, `SearchWorkspace`, `NotificationSettings`, `NotificationInbox` and `OpportunityView` own their specific tasks. Shared `ui.tsx` primitives provide controls/dialogs/announcements. `globals.css` owns semantic tokens and responsive behavior. No new UI framework or dependency was required.

Profiles retain student status, study field, experience, skills, languages, cities (including custom cities), workplaces, schedule, salary preference, categories, employers, course/hackathon interests, hard constraints, notification threshold and opt-in AI/memory preferences. Course/hackathon categories remain explicit choices. Password recovery, email verification, Google linking, saved/history, reversible feedback and account/memory deletion remain available.

## Changed backend contracts

- Additive migration `007_notification_delivery_and_locale.sql`: `users.locale`, `notifications.available_at`, `notifications.cancelled_at` and a due-inbox index. Existing preference values remain unchanged. Readiness requires the new columns.
- `GET /api/opportunities?personalized=true`: 401 without a session; 409 before a profile is saved. Uses the authenticated account's preferences, preserves category limits, excludes known ineligible listings and requires a positive known fit above the baseline score. Public browsing remains available without this flag.
- `POST /api/me/locale`: `{ "locale": "ka" | "en" }`; leaves profile/context version intact, so switching language cannot overwrite a draft.
- `POST /api/me/notifications/preferences`: returns `{ok, preferences, account}` after the committed update. Future inbox and pending email rows are rescheduled or cancelled together. An old queued email job checks its new due time before attempting transport.
- `/api/account/configuration`: includes actual recent worker heartbeat and transport status. The interface distinguishes a saved opt-in from available delivery infrastructure.
- Existing notification deduplication, delivery-time eligibility, consent, quiet hours, caps and uncertain-send handling remain enforced.

The exact deterministic bilingual aliases cover common cities, languages, fields and schedules. They do not translate arbitrary source text or establish eligibility from an unsupported model claim.

## Language behavior

`cc_locale` is a one-year SameSite=Lax cookie plus a local-storage fallback that remains until browser data is cleared. Server rendering reads the cookie; first visit defaults to Georgian. Signed-in changes also save the locale for subsequent emails. Existing account locale is preserved independently from profile/context changes. Dates use Asia/Tbilisi and `Intl`; browsers without Georgian ICU use Georgian month labels with timezone-correct formatted date parts. Known server errors have bilingual equivalents; unexpected failures use a localized recovery message.

## Local verification

All database checks used guarded loopback `careercards_test*` databases, isolated schemas and synthetic accounts/listings. External model, OAuth and email transports were disabled. Synthetic browser fixture routes exist only in `backend/tests/live_server.py`, never in the production application.

- Backend: **46 tests passed**, including persistence and user isolation, bilingual deterministic fit, personal-category constraints, base-only listing exclusion, daily/instant inbox delivery, rescheduling, deduplication, pause cancellation, stale-job delivery guard and scanner-safe localized unsubscribe.
- Frontend: **18 tests passed**, one optional legacy HTTP test skipped; the real HTTP five-card journey is covered by Playwright. Tests also check translation catalog completeness and Georgian dates when the browser lacks locale data.
- Production build, lint (no ESLint findings) and TypeScript checks passed.
- Browser: the existing four Playwright journeys passed; three new journeys passed for actual registration/profile reload, personal results/empty/failure, opt-in/instant/daily/disable/dedup/inbox and persisted language across 375/768/1440px layouts. On this restricted Windows session the test runner required interruption after test completion while terminating server children; Linux CI is the authoritative complete runner result.
- [GitHub Technical checks passed](https://github.com/mategvetadze/Development-course-project/actions/runs/49747360081) on `7725323`, including the corrected UI and added regressions. Linux CI completed all seven browser journeys and normal teardown successfully.
- Manual rendered review used the built app, not design mockups. The Impeccable detector returned zero findings. The prescribed first-viewport capture passed at 1440×900 and 375×812 after correcting mobile density; the final mobile action spans y=705–776 inside the 812px viewport. No horizontal document overflow was observed for the main, profile or notification views. The unsaved dialog held focus.

### Finish review and correction

A fresh Impeccable reviewer assessed the actual renders against the selected code sketch and contract, then returned three material fixes. One correction batch addressed them; the same reviewer returned **ship for F1–F3**, without claiming a new whole-surface review or formal WCAG certification.

| Finding | Correction and observed result |
|---|---|
| F1: clearing the last notification channel falsely looked like opt-out and locked the channel controls | Editable enablement now follows `paused`. Actual browser validation leaves opt-in checked, keeps the channel editable, focuses its checkbox and sends no invalid save request. |
| F2: Georgian mobile navigation left a final character on its own line | More horizontal space without shrinking type. Both light/dark measurements are 16.5px high with a 16.5px line height at 375px. |
| F3: optional experience was rejected when blank | Blank explicitly saves the API default of zero, explained in both languages. An actual local save restored `0`; the browser regression checks that response. |

The independent documenter recorded the actual token system in root `DESIGN.md` and its rendering sidecar. Runtime capture files remain ignored local verification artifacts. No screenshots are presented as human research, physical-phone testing or production usage.

## Run and deployment handoff

Use [frontend setup](../app/README.md) and [backend setup](../backend/README.md). From `backend/`, inspect with `python -m scripts.migrate`, then apply only to the verified target using `python -m scripts.migrate --apply --expect-database YOUR_VERIFIED_DATABASE_NAME`. Start `python -m uvicorn app.main:app --reload --port 8000 --no-access-log`. In `app/`, configure `NEXT_PUBLIC_API_URL` for that API and run `npm.cmd run dev` on Windows (`npm run dev` elsewhere). API and browser origins must match configured `FRONTEND_URL`, `PUBLIC_API_URL`, `CORS_ORIGINS` and registered OAuth callback.

Start browser-independent work from `backend/` with `python -m scripts.worker --once` or `python -m scripts.worker --loop`. The prepared GitHub worker schedule remains opt-in. `DATABASE_URL`, `ADMIN_TOKEN`, `APP_ENV`, origin settings and the existing provider configuration stay server-side. Email needs an approved sender (`EMAIL_TRANSPORT` and SMTP or Gmail sender settings), verified opted-in recipients, and the worker; Google sign-in alone does not send email.

Daily availability is the next 09:00 Asia/Tbilisi, subject to quiet hours. Instant means after actual discovery and selection. Recurring scanning can be delayed on its host; no continuous runtime or exact delivery guarantee is claimed. SMTP acceptance is different from confirmed receipt, and uncertain transport attempts remain uncertain rather than blindly retried.

This task does not deploy the redesign, migrate a production database, enable a scheduler, change account credentials or move `m2-quality`. Provider connectivity, interactive Google OAuth, physical-phone/mobile-data testing, production PostHog reconciliation and independent human AI grading are separate checks. Local synthetic outcomes do not count as course production evidence. The read-only lecturer reference is unchanged.
