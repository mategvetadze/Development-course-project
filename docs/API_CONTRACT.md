# Backend API contract — 17 December 2026

This is the backend phase handoff. Read with `backend/README.md`,
`03-build/architecture/architecture.md`, `docs/AI_SYSTEM.md` and
`docs/IMPLEMENTATION_REPORT.md`. Generated `/openapi.json` is the field/type
reference. Existing Next.js screens are unchanged; new capabilities need frontend
wiring. All paths below are relative to the FastAPI origin; the existing browser
proxy prepends `/service`.

Independent verification: [focused backend audit](FOCUSED_BACKEND_AUDIT.md).
Local core flows pass; live semantic enrichment, English summary quality, hosted
worker availability and actual email delivery remain limited/unverified. Frontend
flows must support these states without promising AI output or delivery.

## Authentication and transport

Account identity comes exclusively from `cc_session`, an HttpOnly, SameSite=Lax
cookie (Secure in production). Use `credentials: 'include'`. Mutations require an
allowed Origin; cookie-authenticated requests without Origin need
`X-Requested-With: CareerCards`. Do not submit an owner ID. Private responses use
`Cache-Control: no-store`. Use HTTPS in deployment.

| Method/path | Request | Result |
|---|---|---|
| POST `/api/account/register` | `email`, `password` (10–128 chars), optional `password_confirmation`, `locale: ka/en` | Account and session; new accounts have automatic alerts paused |
| POST `/api/account/login` | Same credentials; confirmation optional | Account and new session |
| POST `/api/account/logout` | No body | Removes this session |
| GET `/api/me` | Session | Own account, profile, context_version, verification/Google status, inferred signals, notification settings |
| POST `/api/me/locale` | `{"locale":"en"}` | Saved locale; context version unchanged |
| GET `/api/account/configuration` | Public | Configured transports, missing setting names, actual worker heartbeat, discovery interval; no credentials |
| GET `/api/account/google/start` | Browser redirect | Existing browser-bound PKCE flow (`openid email`) |
| POST `/api/me/verify-email` | Session | `queued: true`, **pending**, or 503 when transport absent |
| POST `/api/account/verify-email` | `token` | Consumes expiring single-use challenge |
| POST `/api/account/forgot-password` | `email` | Same acknowledgement for existing/nonexistent accounts; 503 if sender unavailable |
| POST `/api/account/reset-password` | `token`, `password`, optional `password_confirmation` | Updates password; revokes sessions and remaining reset challenges |
| POST `/api/me/delete` | `{"confirm":"DELETE"}` | Deletes owned account/context/CV/history/cache/jobs; independent anonymous course records remain separate |

New frontend registration/reset forms should require confirmation locally and send
it. Omission remains compatible with old clients; a supplied mismatch returns 422.
Login accepts the same password length policy. No tokens/passwords are echoed in
validation errors. A transport accepting mail is not evidence of inbox delivery.

## Saved profile and free-text preferences

`POST /api/me/preferences` accepts:

```json
{
  "context_version": 1,
  "preferences": {
    "study_field": "Computer Science",
    "career_preferences": "ვეძებ junior developer-ის ან მათემატიკის რეპეტიტორის პოზიციას",
    "desired_roles": ["developer", "tutor"],
    "excluded_roles": ["sales"],
    "preference_modes": {"city": "any"},
    "cities": [],
    "ai_personalization": false,
    "cv_ai_consent": false
  }
}
```

Returns the updated account. A stale version returns 409. Submitted preference
fields merge into existing preferences; omitted new fields survive old clients.
To clear a field, send `""`, `[]`, or `null` where allowed. Existing fields remain:
`skills`, nullable `experience_years`, `student_status`, `cities`, `workplaces`,
`schedule`, `languages`, `salary_min_gel`, `preferred_employers`, `categories`,
`interests`, `hard_constraints`, `exploration`, `ai_personalization`.

Additional fields: `education` (1000 chars), `professional_context` (2000),
`career_preferences` (6000), `desired_roles`, `strict_roles`, `excluded_roles`,
`excluded_industries`, `excluded_cities`, `excluded_workplaces`, `cv_ai_consent`.
Label lists are bounded and do not accept contact details/URLs.

`preference_modes` supports city/workplace/schedule/salary/language/experience:
`unknown`, `any`, `specific`. Any ignores positive filtering for that dimension;
explicit exclusions still apply. Specific requires an actual value. Unknown/missing
does not mean disallowed. If a mode is omitted, legacy selected values retain their
meaning. Absent experience is now null, absent status unknown, absent city/language
lists empty; explicitly stored historic values remain unchanged.

`POST /api/me/career-preferences` is a narrow alternative:
`{"context_version":2,"career_preferences":"..."}`. It preserves the original
Georgian/English/mixed text and other profile fields, increments context_version,
and queues ranking. Save the profile first to complete onboarding.

`POST /api/me/reset-memory` clears bounded inferred weights, retaining original
feedback/events and saved/dismissed choices. `POST /api/me/reset-profile` with
`{"confirm":"RESET"}` clears manually entered profile/preferences and onboarding;
it does not delete the separately managed CV or account history.

## CV lifecycle

| Method/path | Contract |
|---|---|
| POST `/api/me/cv` | **Raw file bytes**, not multipart/JSON. Content-Type `application/pdf` or `application/vnd.openxmlformats-officedocument.wordprocessingml.document`; default max 5 MiB |
| GET `/api/me/cv` | Own metadata/status, bounded literal professional mentions; never raw document/text or a download URL |
| DELETE `/api/me/cv` | Removes own document, extracted context, private semantic caches and recommendation records; increments version |

Browser example: fetch(`/service/api/me/cv`, {method:'POST',credentials:'include',
headers:{'Content-Type':file.type,'X-Requested-With':'CareerCards'},body:file}).
The existing JSON request helper must not serialize the File or force JSON here.
The Next.js proxy's body-size limit must permit 5 MiB; verify before frontend release.

Status response: `id`, `status: processing/ready/failed`, `media_type`, `byte_size`,
`professional_facts`, `error_category`, timestamps. Upload adds `context_version`
and `reused`. GET with no CV returns `{"status":"absent"}`. Same ready file is
reused by hash. A validated replacement discards previous extracted context before
parsing; a parse failure leaves a clear failed state, not the previous CV.

Errors: 408 upload timeout, 413 size, 415 unsupported MIME, 422 signature mismatch,
429 rate/parser busy, 503 missing encryption key. A syntactically accepted upload
can return HTTP 200 with `status: failed` and categories including
`no_reliable_text_or_ocr_required`, `encrypted_document`, `archive_limit`,
`active_content`, `document_processing_timeout`, `resource_isolation_unavailable`.
Check the processing status as well as HTTP status. No OCR is implemented.

## Manual search and recommendations

`POST /api/me/searches`, no body, starts and completes a bounded **catalog** search
synchronously. Requires session and saved profile (401/409 otherwise); independent
of automatic alerts. It does not scrape sources or call Gemini synchronously.

```json
{
  "search_id":"uuid",
  "status":"partial",
  "retrieval":"collected_catalog",
  "live_source_refresh":false,
  "items":[{
    "id":"uuid", "url":"https://source.example/vacancy/123", "revision":1,
    "data":{"title":"...","description":"..."},
    "match":{
      "classification":"potential", "score":55,
      "score_kind":"ranking_points_not_probability",
      "eligibility":"unknown", "reasons":["..."], "caveats":["..."],
      "explanation_source":"deterministic", "ai_status":"disabled"
    },
    "summary_url":"/api/opportunities/uuid/summary?language=ka"
  }],
  "total":1, "no_results":false, "context_version":3,
  "candidate_pool_limited":false, "candidates_evaluated":10,
  "sources":[], "ai_status":"disabled"
}
```

Items are capped at 30. `GET /api/me/recommendations?page=1` paginates current
version/revision recommendations (30/page); old/reviewed/expired results are
excluded. `GET /api/me/recommendation-history?page=1` exposes owned persisted
evaluations, including historic context/revisions, for up to 90 days.
`GET /api/me/searches/{id}` returns own processing/completed/partial/failed record,
count, freshness metadata and timestamps. Results live in recommendation storage;
search-run metadata is not an immutable copy of every result card.

Processing is persisted before evaluation. `completed` means the bounded catalog
evaluation succeeded with healthy/recent configured sources. `partial` means
unconfigured, failed, unchecked or stale sources, or the 2000-candidate cap. An
empty partial catalog is not proof that no jobs exist. `semantic_evaluation_limited`
and `no_results_reason: partial_or_unassessed_catalog` distinguish bounded/pending
semantic assessment from confirmed no matches in the evaluated catalog. Database/service failures
return 503, never successful zero results. If context changes during search, return
`status: context_changed`, empty items, and retry with the current profile; the
search-run record is failed. AI states: disabled, pending, deferred, ready. Matching
continues deterministically when AI is absent; nuanced free text may be unassessed.

Compatibility routes remain: public GET `/api/opportunities` (filters, paging,
saved/history), authenticated `personalized=true`, GET
`/api/opportunities/{id}`. Personalization now uses the same versioned results
and classifications. Structured data retains source URL, unknowns, source evidence,
revision and timestamps. Internal score is sorting policy, not confidence.

## Structured summaries

GET `/api/opportunities/{id}/summary?language=ka` (or en) returns `status`,
`summary`, `language`, `revision`, `source_url`, original normalized `original`,
`error_category`, `personalized:false`. Status: pending/ready/deferred/failed.
The first read enqueues bounded backend work; it does not wait for Gemini.
Top search results also enqueue summaries. Poll this route only for status;
polling does not replace the worker.

Ready summary contains `overview`, arrays `responsibilities`, `requirements`,
`conditions`, `benefits`, `application`, and `missing_information`. Each item is
`{"text":"translated concise statement","quote":"exact source excerpt"}`.
Unavailable fields stay empty. Summary and personalized `match.reasons/caveats`
are separate. Revision/language-specific lookup never returns an older summary
for changed content. No AI configuration means deferred with original source data
still available, not a fabricated summary.

## Saves, feedback and notifications

POST `/api/opportunities/{id}/feedback`:
`{"event_id":"client-generated UUID","action":"dismiss","reason":"location","notes":"..."}`.
Actions: save/unsave/dismiss/restore/open_original/helpful/not_helpful. Existing
reason codes remain, plus position/industry/location/workplace/experience; notes
max 1000 chars. Retries with the same event/body return duplicate=true; reusing the
ID for a different action/owner/body returns 409. GET `/api/me/feedback?page=1`
returns the owner's original events and vacancy snapshots (30/page).

Refinement semantics: `save` bookmarks and marks reviewed; `helpful` marks reviewed
and adds positive feedback without creating a bookmark. `dismiss` and `not_helpful`
are explicit negative reviews and atomically clear `saved` while setting dismissed.
`unsave` removes only the bookmark, not a rejection; the item remains reviewed.
`open_original` alone is not a review. `restore` clears dismissal and resets the
review history boundary; an existing bookmark still keeps an item out of the active
feed. Feedback responses include authoritative `state` (saved/dismissed/opened_at/
reviewed), context_version and duplicate. The latest explicit review event supplies
reviewed state without a schema migration. Manual search, both recommendation reads
and future notification eligibility exclude reviewed items; saved/history remain
separately accessible. No historical feedback events are deleted.

POST `/api/me/notifications/preferences` accepts independent `inbox`, `email`,
`paused`, cadence `instant/daily/digest` (legacy weekly), `daily_time: HH:MM`,
IANA `timezone`, quiet_start/end (hours), threshold (ranking points), max_per_day.
Omitted fields preserve saved values. Email opt-in requires verified email (409).
Return includes preferences and updated account. Default daily delivery is 09:00
Asia/Tbilisi; equal quiet start/end disables quiet hours. See architecture for DST,
rescheduling and in-flight delivery limits.

GET `/api/me/notifications?page=1` returns inbox history, due time and email status;
POST `/api/me/notifications/{id}/read` marks only owned notifications. Inbox-disabled
accounts see no inbox items. Email states are pending/sending/accepted/uncertain/
failed/cancelled; **accepted does not mean delivered**. Pausing cancels future
pending delivery and preserves already available inbox history.

## Errors and compatibility

New machine-readable errors use `{"detail":{"code":"..."}}`; existing endpoints
retain their Georgian detail strings and validation arrays for compatibility.
Clients must handle both. 401 session, 403 origin, 404 absent/not owned, 409 stale
version/missing profile/verification, 422 validation, 429 bounded resource use,
503 unavailable database/configuration. Never display internal exception strings.
No frontend layout/components changed. CORS now additionally permits DELETE.
Apply migration 008 before API/worker; readiness intentionally rejects old schemas.
