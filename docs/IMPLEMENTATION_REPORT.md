# Backend implementation and independent handoff

17 December 2026 · branch `codex/career-workspace-ux` · implementation only.
No commit, push, merge, live migration, deployment, production mail or paid service.
Frontend visuals/components and unrelated untracked skills/workspace files untouched.

## Verified baseline and decisions

The repository already had FastAPI/Psycopg/PostgreSQL migrations 001–007, scrypt
password/session/Google PKCE auth, profiles, safe public connectors, curator review,
deterministic ranking with optional top-candidate Gemini explanation, bounded
feedback memory, saved/history, a durable leased job queue, inbox/email outbox,
email verification/recovery, consent-controlled analytics and weekly five cards.

Gaps: no CV lifecycle or persistent free-text career field; ranking centered on
study field; no general structured AI summaries or persisted recommendation/search
domain; fixed 09:00 Tbilisi digest and six-hour source default; incomplete visibility
of alternative career directions/feedback reasons/removed postings. Missing profile
fields inherited optimistic/default assumptions. Repeated feedback could accumulate
too much influence. Public-source collection and model output still require review.

The selected solution extends existing modules/queue/provider without a new AI
framework, agents, broker, vector database, object storage or paid service. Central
ingestion is independent from per-user delivery cadence. Explicit current interests
take priority over study/CV/behavioral inference. Rules own exclusions, consent and
delivery; optional Gemini supplies bounded semantic judgments and quoted summaries.
Internal ranking points are deliberately not confidence percentages.

## Implemented capabilities

| Capability | Implementation and practical state |
|---|---|
| Persistent context | Existing JSON profile extended; original free text, roles, exclusions, unknown/any/specific modes, education/professional context, distinct AI/CV consent; omission-preserving saves and context version conflict protection |
| CV | Session-owned PDF/DOCX raw upload/status/replace/delete, MIME/signature/size/rate/time/page/ZIP/XML bounds, isolated process memory/CPU limits, encrypted reusable extracted text and literal mentions; original files never persisted; no OCR |
| Recommendations | Shared deterministic/manual/background catalog pipeline, bounded ka/en role vocabulary, optional consented semantic judgments, strict contracts/quote checks, four classes/caveats, revision/context persistence and history |
| Summaries | Structured ka/en general summary queue/cache, exact source excerpts, separate personalized explanations, explicit pending/deferred/failed states, revision invalidation and original source data |
| Feedback | Existing reversible saves/dismiss/restore retained; richer reasons, private notes, original public vacancy snapshots, idempotency and bounded/decaying inferred signal; repeated same attributes do not accumulate unlimited weight |
| Manual search | Immediate authenticated saved-context catalog evaluation with source freshness, caps, pending AI/partial/no-results/service-failure distinction; independent of notification opt-in |
| Collection | Existing permitted connectors preserved; two-hour configurable global default/custom overrides, canonical-ingestion locking, savepoint isolation, persisted failures, queued matching in collection pass, bounded availability rechecks and conservative stale review |
| Scheduling | Existing CLI leased durable worker extended with summaries and result persistence; loop checks every five minutes; opt-in hourly GitHub fallback prepared but inactive |
| Notifications | Independent channels, instant/daily/legacy weekly, saved local time/IANA timezone/quiet hours, daily consolidated email, persisted pending items, opt-out/reschedule, current match/expiry/verification rechecks and unique delivery keys |
| Auth/security | Existing auth preserved; optional compatible password confirmation with validation, reset revokes other reset challenges; session ownership on new APIs, privacy-safe errors, private cache invalidation and account cascading deletion |
| Handoff | API/OpenAPI contracts, architecture, AI/retention/deployment descriptions and independent audit priorities |

## Database changes and safe migration

`008_career_context_and_recommendations.sql` adds:

- `cv_documents`: unique owner; unique document UUID; state, hash, MIME, size,
  encrypted extracted text, literal professional facts and timestamps.
- `search_runs`: owner/context, processing/completed/partial/failed, count,
  operational metadata/timestamps; owner history index.
- `recommendation_results`: unique owner/vacancy/context/revision, structured match,
  evaluation time; current and historical lookup.
- `vacancy_summaries`: unique vacancy/revision/language, pending/ready/deferred/
  failed result/error/timestamp.
- Feedback notes, reason codes and public vacancy snapshot; summary job kind;
  source default-interval flag; evidence reachability/check timestamps; FK/query indexes.

New owner tables cascade on account deletion. Existing preferences/feedback/card
data are not reset. Source intervals equal to the historic six-hour default become
system-managed two-hour intervals; other customized values survive. A six-hour
value deliberately customized to equal the old default is indistinguishable from
that default; an operator can reapply it through source admin (which marks it custom).
Original migration files are unchanged. Inspect the target then apply with the
existing runner and explicit `--expect-database`. Readiness fails without 008.
No schema downgrade/drop is provided for populated data; use reviewed forward fixes.

## Deployment dependencies and limits

Required: PostgreSQL with migrations; stable shared `TOKEN_ENCRYPTION_KEY`; updated
lockfile dependencies; separately operating worker. AI requires configured Google
key/model, confirmed free-tier policy and actual quota; email requires TLS SMTP or
authorized Gmail sender, stable encryption key, verified recipient and consent.
Secrets were neither printed nor committed. Existing ignored env files were not edited.
This task did not inspect/use live credentials to claim provider availability.

Use `python -m scripts.worker --loop` in an existing supervised process for prompt
post-discovery matching and delivery. New defaults do not activate hosting. The
hourly opt-in Actions fallback can delay selected-time/instant delivery by an hour
or more and requires default-branch opt-in/secrets; it is not an exact-time service.
[GitHub's schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
describes delays and inactivity disabling. No paid Render service was created; no
flagged Render worker scripts/instructions were used. CPU/runtime usage increases
with user count; current pilot budgets/caps require capacity planning before growth.

Known limitations:

- Existing frontend has no new CV/free-text/summary/delivery-time controls. The next
  session must wire the API, raw-file proxy body limit/timeouts and disclosures.
- No new live source permission or parsing accuracy verification was performed.
  Existing robots/host/SSRF/rate safeguards remain authoritative; operators must
  review terms/permissions. LinkedIn remains authorized supplied-text import only.
- Exact canonical identity or source/external identity is deduplicated; differently
  linked cross-source copies are not merged speculatively. Similar titles alone
  are not identity. Removed records are detected gradually by bounded rechecks,
  not instantly. Fourteen-day unseen records return to review. A reachable URL
  alone does not prove a listing is still accepting applications.
- Source adapters retain bounded sanitized descriptions/evidence, not a complete
  raw HTML archive. Missing source facts remain missing. Structured sections may
  be populated from description by summaries without inventing canonical facts.
- CV scanned/image-only PDFs, encrypted documents, excessive/active documents fail
  explicitly. Literal extraction is intentionally limited; no automatic verified
  qualifications, proficiency, years or degrees are inferred. pypdf notes memory
  risks for content streams; isolation/limits reduce exposure, not a full sandbox.
  [Parser documentation](https://pypdf.readthedocs.io/en/latest/user/extract-text.html).
- AI output quote checks verify membership, not complete semantic entailment.
  Georgian quality and nuanced matching need independent evaluation. AI candidate
  count/daily budgets mean some candidates remain deterministic/pending/deferred.
  Lexical retrieval is a small vocabulary, not universal Georgian language analysis.
- Unknown student eligibility remains a search caveat and currently prevents
  automatic notification, reducing coverage conservatively. Missing requirements
  never imply qualification. A new backend cannot certify employer source truth.
- No delivered/bounce webhook exists for SMTP/Gmail; accepted remains accepted.
  Ambiguous sends are uncertain without blind retries. Already in-flight sending
  cannot be recalled by a concurrent opt-out. Configure the loop worker for
  30-minute account challenge expiry; an hourly fallback is unsuitable for timely
  verification/reset mail.
- Daily digest batches at most 100 due selected entries and respects selection
  caps; excess remains pending for a later local day. Inbox entries become due
  individually at the digest slot; email is the consolidated channel.
- No comprehensive test, load benchmark, adversarial security or live AI/email
  audit occurred. Existing course/human/production evidence gaps remain open.

## Privacy and retention

CV original bytes exist only in bounded API/subprocess memory during parsing.
No original filename/download URL/raw content goes to logs, analytics or shared
public responses. Encrypted text and literal mentions remain until replacement,
CV deletion or account deletion. Failed uploads retain bounded metadata/error,
not original bytes. Processing interrupted beyond five minutes is marked failed.
The encryption key must be backed up securely; losing/changing it makes retained
CVs unreadable until the old key is restored or users replace/delete them.

AI is optional; separate CV consent controls minimized relevant excerpts/mentions.
Contact-pattern removal is not guaranteed name anonymization. The future UI must
explain provider data use before opt-in; no legal compliance claim is made. Public
source summaries remain shared. Account deletion removes owned CV, feedback,
notifications/outbox, searches/results, private semantic caches/jobs/run rows and
sessions. CV-only deletion removes extracted context and private recommendation/
semantic caches, while original user feedback and historical notification messages
remain account history; it does not recall provider copies or previously sent mail.

Search/evaluation history is purged after 90 days by the operating worker. Private
semantic/explanation cache is purged after seven days and immediately on CV/account
deletion or replacement (old profile versions are not served); original feedback/saves and account notification
history remain until account deletion. Public source/cache history is independent
of account deletion. Backups/provider retention and the semester-end anonymous
course purge remain operator responsibilities, not silently certified here.

## Minimal checks actually performed

- Python 3.12 import/OpenAPI construction and compileall; dependency `pip check`.
- Disposable **loopback** PostgreSQL schemas: additive 007-to-008 upgrade preserves
  an existing account; second migration application is idempotent; scheduling queues
  six source jobs; FastAPI lifespan, liveness/readiness and OpenAPI initialize.
- Four focused boundary tests cover manual alternative-role search/ownership/
  feedback, CV encryption/reuse/deletion, and quoted summary/notification outbox
  boundaries, plus semantic checkpoint/candidate-budget reuse on resume. The CV
  boundary check includes both PDF and DOCX parsing.
- Mocked AI summary and email acceptance only. No real AI accuracy or external
  mail delivery is claimed. No frontend/browser, full suite or penetration campaign.

Final command outcomes and any remaining blockers are recorded in
`docs/backend-progress.md`. Existing tests remain; their shared fixture additionally
applies migration 008. No assertion was disabled or weakened.

## Independent auditor priorities

1. Cross-user/CSRF access for every new endpoint, session expiry/account deletion
   during parsing/AI/delivery; deletion races and absence of private orphan caches.
2. PDF/DOCX bombs, malformed ZIP/XML, active content, scanned/encrypted PDFs,
   subprocess memory/time enforcement on deployment OS, disconnects and upload proxy.
3. Existing 001–007 migration variants, checksum protection, custom source intervals,
   preserved historic accounts/default semantics and frontend nullable values.
4. Georgian/English/mixed free text, alternative/negated roles, transferable skills,
   strict/excluded/any/unknown modes, missing salary/experience/language and explicit
   preference precedence over CV or stale behavior.
5. Quoted-but-unsupported AI claims, prompt injection, malformed JSON, model outage,
   quotas/input caps/cache invalidation, CV consent/redaction, natural Georgian
   summaries and separate personalized explanations. Do not equate quote membership
   with grounded truth.
6. Concurrent ingestion/repeated source IDs/canonical URLs, partial parser/source
   failures, robots/redirect/DNS rebinding, stale/removed/updated sources and revision
   transitions through curator approval. No synthetic real-source success claims.
7. Worker overlap/crash recovery/lease renewal, queue starvation, old contexts,
   malformed-output retry ceilings, scheduler activation and capacity under user load.
8. Instant/daily/weekly, quiet hours, DST gaps/folds, selected-time changes, caps,
   expired/dismissed matches, opt-out versus sending races, provider acceptance versus
   confirmed delivery, uncertain sends and duplicate digest prevention.
9. Auth confirmation/reset/verification/Google regression, old JSON client/profile
   compatibility, original weekly-card flow/consent/analytics and all existing tests.
10. Live host configuration, supervised worker/transport availability, actual email
    receipt, privacy disclosure/provider retention and academic evidence separately.

## Changed file map / frontend reading order

New modules: `backend/app/cv.py`, `document_parser.py`, `recommendations.py`,
`summaries.py`, `routers/career.py`; prompts `semantic.txt`, `summary.txt`;
migration 008; focused `backend/tests/test_career_context.py`.

Extended: `accounts.py`, `ai.py`, `config.py`, `contracts.py`, `jobs.py`, `main.py`,
`matching.py`, `notifications.py`, `connectors.py`, `sources.py`, routers account/
health/opportunities/platform_admin; prompt manifest; requirements/lock;
`.env.example`; shared test migration fixture; opt-in worker workflow.

Frontend session reading order: PRODUCT.md → docs/API_CONTRACT.md → docs/AI_SYSTEM.md
→ 03-build/architecture/architecture.md → backend/README.md → this report →
07-legal/privacy-notice.md → existing docs/ux-implementation.md for the preserved UI.
No generated local check scripts, credentials, skills or uploaded private files
belong in a commit. Working tree remains reviewable and uncommitted.
