# CareerCards pilot privacy notice

Updated 12 December 2026. This replaces the earlier anonymous-only notice for the expanded implementation. Production has not been redeployed; the visible current Next.js notice is `/privacy`, and the supported Jinja page links to the configured frontend.

| Data | Purpose and access | Retention/control |
|---|---|---|
| Random browser metric ID, five-card decisions/reasons, DB-derived timing | Course experiment; PostgreSQL and allowlisted PostHog EU events; project operators | Semester-end deletion is team work planned for February 2027, not an implemented automatic purge |
| Email, scrypt password hash or verified Google subject, hashed sessions | Private account access, cross-device saves, requested recovery and opted-in alerts; API/DB operators | Account deletion removes sessions/account-owned data; reset links expire in 30 minutes, sessions expire by configured policy |
| Study/profile labels, explicit preferences, feedback events, bounded inferred preferences, saved/history state | Deterministic matching and reversible personalization; session ownership prevents other students accessing it | Inspect/reset memory, reset profile, or delete account in settings |
| Inbox/preferences and email outbox | Verified opted-in match delivery; requested verification/recovery messages; sender transport | Pause/unsubscribe anytime; account deletion removes owned rows; provider acceptance does not prove inbox delivery |
| Public listing text, canonical URLs, content hashes and field evidence | Source provenance, curation, freshness and deduplication | Shared source data stays independent of account deletion; source refresh/expiry is not a retention purge |
| Sanitized job/runtime/audit status and counts | Reliability, budget enforcement and curator review | Operators; no raw credentials or private profile text in analytics/logs |
| Sender refresh token (optional Gmail API) | Narrow `gmail.send`, never inbox read | Encrypted server-side with `TOKEN_ENCRYPTION_KEY`; explicit revoke/disconnect |

## External processing

Google Gemini receives sanitized public source evidence for extraction. Personalized AI explanation is **off by default** and enabled by an explicit profile checkbox; it sends only matching attributes, bounded inference/recent-notification context and the relevant opportunity. Email, password, OAuth tokens and application/CV text are not sent. Contact patterns are stripped; profile labels are bounded and contact/link input is rejected where applicable. Do not enter sensitive free text. On the selected Developer API Free tier, Google may use input/output to improve its products: [official pricing/data-use table](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite). Disabling AI retains deterministic matching.

PostHog uses the EU ingestion host. Only explicit allowlisted five-card events are emitted with pseudonymous IDs, set/card/action/timing, environment and internal flags. Profile/email/Google tokens are not event properties. Autocapture, replay and automatic request/exception capture are disabled. Network processing and hosting logs can still contain network metadata; application settings do not prove all hosting/provider retention or IP-discard settings. Production project retention/IP controls and the external dashboard remain unverified account operations.

SMTP TLS or the connected Gmail API sender receives the destination address and the grounded email body. Alerts require a verified account and current opt-in; account verification/recovery is requested explicitly. A configured test recipient is the only non-product exception. Sender OAuth asks for send permission only, while student Google sign-in asks for `openid email`. Receiving at Gmail requires neither mailbox access nor student Gmail-send consent.

## Access, reset and deletion

Project operators with DB/admin access can inspect stored information. Other students cannot access private data by supplying another user ID; cookies establish ownership. Settings expose inferred preference reset, explicit profile reset, sign-out and typed account deletion. Account deletion removes profile, feedback, saved/history, notification/outbox, sessions, private ranking cache and account jobs/run records. Existing independent anonymous course records, provider records and backups are not automatically removed or renamed. Before account linking, multiple anonymous IDs may already exist; the product does not claim verified natural-person measurement.

Use the established project contact, Instagram @Saba_Tabukashvili, for anonymous data requests; provide browser ID privately, never publicly. The old “delete an entire day's decisions” suggestion is superseded: identify the requested pseudonymous records before any operator deletion. Do not invent a production purge having happened. Pilot data is intended to remain until account deletion or semester end (February 2027); the team must perform and verify semester-end/backup/PostHog administration. Expired challenges/sessions are cleaned by the worker; personalized ranking cache expires after seven days. Global evidence/extraction cache has no automatic semester-end purge.

## Boundaries still requiring verification

Admin access uses a shared secret, not individual curator identities; audit records cannot prove which teammate acted. Anonymous endpoints remain compatible and cannot prove a real person owns every submitted random ID. DB uniqueness protects retries, not Sybil submissions. Source text is untrusted and escaped; models cannot publish or send. Free hosting/provider quotas and schedules can delay availability. Google OAuth interactive login, provider-side retention settings, deployment HTTPS/cookie behavior and the course production/phone gate require external checks; see `docs/testing-handoff.md`.
