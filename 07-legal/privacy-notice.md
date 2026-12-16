# CareerCards pilot privacy notice

## Backend source update — 17 December 2026

The backend now implements optional CV and original free-text career preferences.
This describes repository behavior, not a claim that the new schema/features are
deployed. The frontend phase must update the displayed notice and separate consent
controls before enabling these new APIs in the product.

PDF/DOCX original bytes are processed in bounded memory and discarded; no public
file URL exists. Extracted text is Fernet encrypted in PostgreSQL with private
metadata/literal professional mentions. It remains until replacement, CV deletion
or account deletion. Failed parsing retains metadata/error only. No CV content,
private preferences or notes enter analytics. CV deletion also removes private
semantic caches and recommendation records; prior account feedback and historical
notification messages remain until account deletion. Provider copies/backups or
previously sent mail are not automatically recalled.

Career preferences/feedback notes are stored verbatim under the account. AI is
optional. Separate `cv_ai_consent`, off by default, controls sending bounded
relevant excerpts/mentions to Google when AI personalization is also enabled.
Without CV consent, CV-derived context stays local. With it, no full CV/file is sent;
contact-pattern removal does not guarantee removal of every embedded name. Original
free-text preferences are minimized/bounded and contact-sanitized for opted-in
semantic matching. Users should avoid unnecessary sensitive/contact data. Provider
data-use terms need review in the deployed project's current configuration.

New tables: `cv_documents`, `search_runs`, `recommendation_results`,
`vacancy_summaries`; feedback adds private notes and public vacancy snapshots.
Search/evaluation history is purged after 90 days and private AI cache after seven
days by an operating worker. Other owned account history persists until account
deletion. Shared public vacancy summaries are not private account data. The
deployed schema/backup retention remain independently unverified. Full details:
[implementation report](../docs/IMPLEMENTATION_REPORT.md) and
[AI context/consent](../docs/AI_SYSTEM.md).

The older dated observations below are retained as historical evidence. Their
earlier no-CV external-processing statement is superseded by this explicit optional
CV processing policy for the new backend APIs.

Updated 13 December 2026. A student project. The supplied Railway root currently serves the legacy anonymous Jinja journey. A read-only inspection confirmed only six original tables in its matching Neon database: card_sets, cards, decisions, student_set_sessions, card_set_completions and analytics_outbox. The account/profile/email rows below describe the expanded repository implementation, not data proved to exist in that deployed database. Next.js /privacy exists in source; a live Railway privacy route or expanded deployment has not been verified. See the dated production observation and consent section.

## What we hold

**16 December 2026 source update:** migration 007 adds `users.locale` (`ka`/`en`) and notification due/cancellation timestamps. The browser stores `cc_locale` in a one-year cookie and in local storage until the browser data is cleared; signed-in changes also store the account language for emails. These preferences do not enter analytics or change profile-ranking context. New accounts start with automatic alerts paused. Inbox and email scheduling use the saved cadence/quiet hours; disabling cancels pending future items while preserving already delivered history. This source update was verified on a disposable local database, not deployed by this task. Earlier deployment observations below remain dated evidence.

| What we hold | Why | Where it lives | Who can see it | How long |
|---|---|---|---|---|
| `decisions.anonymous_id` (random browser ID), `decision`, `skip_reason`, `ms_on_card`, `created_at` | To count how many students finish five apply-or-skip decisions (our course experiment) | Our PostgreSQL database (Neon) | Authorized project operators with database access; individual grants not audited | Until semester end, February 2027, or until a deletion request |
| `student_set_sessions`, `card_set_completions`: `anonymous_id`, `started_at`, `completed_at`, `ms_total`, `apply_count`, `skip_count` | To measure how long the five cards take | Our database | Project operators | Same |
| PostHog events `student_opens_card_set`, `student_views_card`, `student_decides_card`, `student_completes_card_set`: `set_id`, `card_id`, `decision`, `skip_reason`, `ms_total`, `source`, pseudonymous ID | To read the same counts in a dashboard | PostHog, EU host | Project operators | PostHog project retention (not yet verified by us) |
| `users.email`, password hash (scrypt) or Google subject ID | So you can sign in and keep saves across devices | Our database | Project operators; the app only shows you your own | Until you delete your account |
| `account_sessions` (hashed), `account_challenges` (reset and verify links) | Keeps you signed in; recovery | Our database | Project operators | Sessions expire by policy; reset links expire in 30 minutes |
| Profile labels, preferences, inferred preferences, `feedback_events`, saved and history state | To rank openings for you and let you reverse it | Our database | You (settings); project operators | Until you reset memory, reset the profile, or delete the account |
| `notifications`, `email_outbox` | Opted-in email about matching openings | Our database; sender SMTP or Gmail API | You; project operators; the mail sender | Until account deletion or a verified retention purge; pause/unsubscribe stops future mail, not existing history |
| Public opening text, URLs, content hashes, `opportunity_evidence` | Show where each card came from; remove duplicates | Our database | Project operators; curator | Shared source data is not removed by account deletion |
| Job and run records, `admin_audit` | Reliability and curator review | Our database | Project operators | Sanitized: no passwords or profile text |
| Sender refresh token (optional Gmail API) | Send alert emails from one sender account | Our database, encrypted | Project operators | Until disconnected |

## Source-level personal-data inventory (deployed scope distinguished above)

The following inventory was cross-checked against the database
schema, migrations, application contracts and analytics events.

| Table or event | Personal or pseudonymous data | Purpose | Storage and access |
|---|---|---|---|
| decisions | anonymous_id, set_id, card_id, decision, skip_reason, ms_on_card, ms_total, created_at | Store decisions and measure timing | Neon; project operators |
| student_set_sessions | anonymous_id, set_id, started_at, environment, is_internal | Measure sessions and exclude internal traffic | Neon; project operators |
| card_set_completions | anonymous_id, set_id, started_at, completed_at, ms_total, qualifies, apply_count, skip_count, environment, is_internal | Measure completion and reliability | Neon; project operators |
| analytics_outbox | distinct_id, event, properties, occurred_at, delivery metadata | Reliable event delivery | Neon and PostHog; operators |
| users | id, email, email_verified, password_hash, google_sub, locale, preferences, inferred preferences, notification preferences, account timestamps | Authentication, interface/email language and personalized recommendations | Neon; operators and account owner |
| account_sessions | user_id, token_hash, created_at, expires_at | Account authentication | Neon; operators |
| account_challenges | user_id, token_hash, purpose, payload, expires_at | Account verification and recovery | Neon; operators |
| auth_limits | key_hash, window_start, attempts | Prevent authentication abuse | Neon; operators |
| account_metric_identities | user_id, anonymous_id, created_at | Maintain consistent pseudonymous identity | Neon; operators |
| feedback_events | user_id, opportunity_id, action, reason, occurred_at, context_version | Improve recommendations and preserve feedback | Neon; operators and account owner |
| user_opportunities | user_id, opportunity_id, saved, dismissed, opened_at, updated_at | Saved opportunities and history | Neon; operators and account owner |
| notifications | user_id, opportunity_id, title, body, score, read_at, created_at, available_at, cancelled_at | Relevant opportunity alerts and consent-controlled timing | Neon; operators and account owner |
| email_outbox | user_id, notification_id, purpose, payload, delivery state, provider_id, timestamps | Optional email delivery and account verification | Neon and email provider |
| jobs and runtime_runs | user_id, context_version, opportunity_id, execution status, timestamps | Background processing and reliability | Neon; operators |
| ai_cache | cache_key, result, model, prompt_version, created_at | Cache AI explanations | Neon; operators |
| provider_connections | encrypted_refresh_token, scopes, status | Authorized email provider connection | Neon; operators |
| admin_audit | action, object_id, created_at | Track administrative operations | Neon; operators |
| PostHog events | distinct_id, set_id, card_id, position, source, decision, skip_reason, ms_on_card, ms_total, qualifies, completion_id, metric_version, environment, is_internal | Product analytics and reliability | PostHog EU project; operators |
| Browser storage | Anonymous browser ID, session cookie, first-view timing, cc_locale cookie/local-storage preference | Restore sessions, decisions and chosen interface language | Student browser |

Account preferences include study field, skills, experience, student
status, preferred cities, workplace, schedule, languages, salary
preferences, categories and interests.

Personalized AI processing is optional. Passwords, authentication
tokens and private contact details must not be included in AI
prompts or analytics events.

Production retention settings and migration status require
independent confirmation.
## External processing when the expanded feature is enabled

- **Card and source extraction:** public opening text, with contact patterns removed first, goes to Google Gemini (Developer API, free tier). Output is a draft. A curator checks it and the model cannot publish.
- **Personalized explanation:** off by default; switched on by a checkbox in your profile. It sends only matching attributes, bounded preference context and the one opening concerned.
- **Never sent:** account email, password, OAuth tokens or full CV files/text.
  The new explicit CV-consent policy above permits only bounded relevant excerpts
  and literal mentions for opted-in personalization.
- On the free tier Google may use inputs and outputs to improve its products ([pricing and data-use table](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)). Do not type sensitive free text into your profile. Turning AI off keeps the rule-based matching.

## How to ask us to delete your data

- **With an account:** Settings, typed account deletion. It removes profile, feedback, saved and history, notifications, outbox rows, sessions, ranking cache and account jobs.
- **Anonymous data:** message Instagram @Saba_Tabukashvili (a team member reads it). Send your browser ID privately, never publicly. We will find the pseudonymous rows before deleting them.
- **Not removed automatically:** older anonymous course records, provider copies and hosting backups. Semester-end deletion in February 2027 is team work we still have to do and verify.

## The consent line and exact deployment evidence

**Observed live at 13 December, 21:23 Asia/Tbilisi:** `https://development-course-project-production.up.railway.app/` returns the old persistent footer: "Anonymous decisions only. No names or contact details." Another source paragraph says choices are recorded with a random ID, but is inside #root and is replaced by client rendering. Neither observation proves the updated copy has been deployed.

**Prepared persistent five-card notice** in backend/app/templates/student.html, above #root and therefore above the first card after client rendering:

> CareerCards is a KIU student project. We store your Apply/Skip choices, skip reasons and server-measured completion time with a random browser ID in Neon PostgreSQL, and send defined pseudonymous events to PostHog (EU). This five-card flow does not ask for your name or email. For deletion requests, contact @Saba_Tabukashvili and share your browser ID privately.

This is an information/consent line about the anonymous course flow; it does not assert that a separate legal opt-in checkbox exists. Expanded AI explanation/email each have explicit account opt-in controls. Student Google sign-in does not grant inbox read or sender permission.

The Next.js five-card notice remains: anonymous decisions and completion time are stored; only defined actions go to PostHog, with a link to /privacy. Its presence in source is not production publication.

**Publication status:** current repository copy prepared; live replacement not yet observed. The owner must deploy the reviewed commit on Railway and verify the exact persistent text after cards load/reload. A Git merge alone is not evidence of that host update. [HTTP and SQL evidence](../03-build/analytics/production-observation-2026-12-13.json) contains no student IDs, tokens or private contact information. No production decisions were submitted for the audit.

## What we checked

Six questions, asked of our two busiest flows: **(1) the anonymous five-card journey** and **(2) account sign-in, profile and saves**.

| Question | What could happen | Why it is possible today | What we did, or "known gap" |
|---|---|---|---|
| Who could pretend to be someone else? | (1) Someone submits decisions under another browser ID, or many IDs. (2) Someone guesses a password or abuses reset. | (1) The ID is random and unauthenticated. (2) Email and password are the only proof. | (1) Known gap: we cannot prove one person per ID, and we do not claim to. (2) Register, login and verify are rate-limited; passwords are scrypt-hashed; reset links expire in 30 minutes. |
| What could be changed that should not be? | (1) A decision overwritten. (2) A profile changed by another site. | (1) Anyone holding the ID can write. (2) Cross-site requests. | (1) One row per (set, card, ID) in the database, so a retry cannot duplicate or inflate. Known gap: the ID holder can still write. (2) Account endpoints check the request origin. |
| What could someone do and then deny? | A curator publishes or edits a card and denies it. | Admin uses one shared secret. | Known gap: `admin_audit` records the action but cannot prove which teammate acted. Individual curator logins are the fix. |
| What could the wrong person see? | (1) Another student's decisions. (2) Another student's profile or saves. | (1) IDs are in the browser only. (2) Ownership must come from the session. | (1) Decisions are returned only for the exact browser ID supplied, and we never publish IDs. Known gap: anyone who learned an ID could read that browser's decisions. (2) Private APIs take ownership from a hashed HttpOnly session cookie, not a user ID in the request. Known gap: operators with database access can read everything. |
| What could be made unavailable? | The site, the database or the AI stops. | Free hosting, one database, free Gemini quota (15 attempts per day by default). | Known gap. The API has `/health` and `/health/ready`; when AI quota ends, rule-based matching still works. On 25 Nov the local database was unavailable, and we do not claim production uptime. |
| Who could do more than they are meant to? | The AI feature, or a stranger, publishes. | A job post can contain instructions ("NOTE TO AI"). | The model has no publish, send or write tools; post text is treated as data; every card needs curator approval; case 19 in the eval set tests the injected instruction. Known gap: the admin secret is shared. |

A known gap, written down, is acceptable. An empty row is not.

## Deployment follow-up - 13 December 2026

A later read-only HTTP check observes the original backend root redirecting to the deployed Georgian workspace at https://devoted-education-production-abcb7661.up.railway.app/. Its /privacy route is public and displays the Georgian notice. The backend /?legacy=1 route now displays the exact prepared random-ID/choices/reason/server-time/Neon/PostHog EU/deletion consent outside the client-replaced root. The earlier missing-publication observation is historical and superseded for this displayed copy.

This establishes publication, not a participant's informed-consent conversation or a new database inventory. The earlier six-table read-only inventory retains its original observation scope; deployment of UI alone does not prove that every expanded table or retention job is running. No privacy settings, participant records or production rows were changed by this follow-up.
