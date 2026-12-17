# CareerCards AI system — implemented backend phase

17 December 2026. No agents, vector database or new AI framework. FastAPI,
PostgreSQL jobs, existing Google GenAI SDK and deterministic Python stages remain.
Prompt versions/contracts are in `backend/app/prompts/manifest.json`; prompts remain
subject to the separately requested prompt review and independent evaluation.

## Context and precedence

`accounts.context` loads the authenticated owner's versioned Preferences, encrypted
CV text/derived literal mentions, bounded feedback, saves and notification history.
Manual entries are never rewritten by CV or model output. Explicit desired roles
and free-text current preferences take precedence over field of study. Explicit
conditions/exclusions override inferred signals; absent facts are unknown.
`preference_modes` distinguishes unknown/any/specific; exclusions have separate
fields. Multiple career alternatives can be expressed in Georgian/English/mixed
text and retained verbatim. Structured arrays are the reliable hard-filter route.

CV processing happens once per upload/hash, in a subprocess with 384 MiB process
memory cap, production Linux CPU cap, parent wall timeout, page/text/archive limits
and no extracted disk paths. DOCX uses defused XML, bounded ZIP expansion and ignores
relationships; PDF extraction uses pypdf, rejects encrypted/active-content documents
and does not OCR. Raw originals are discarded. Up to 30,000 extracted characters
are Fernet encrypted in PostgreSQL. Derived skill/language *mentions* are literal
dictionary matches, not qualifications/proficiency. Rich text is preserved encrypted
for local relevance checks. Failures are explicit and interrupted processing is
marked failed by maintenance. Replacement/deletion invalidates private derived caches.

AI personalization is off by default. Separate `cv_ai_consent` is also off. Without
it, neither CV text nor CV-derived mentions are included in semantic provider input.
With both opt-ins, only a bounded relevant excerpt (six lines/1200 chars) and literal
mentions are included. Contact patterns are removed; this cannot guarantee removal
of every personal name embedded in a professional sentence. Users must understand
the external-processing consent before enabling it. No full CV/file is uploaded to
Google. The future frontend must expose this separately and update its privacy copy.

The independent focused audit corrected an indirect consent leak: the deterministic
match sent to the provider is now recomputed without CV text/facts when CV AI consent
is off. Local CV-derived scores, components and reasons must not enter that payload.
See [focused audit evidence and limitations](FOCUSED_BACKEND_AUDIT.md).

## Retrieval, matching and feedback

1. Central connectors collect source evidence, normalize/deduplicate and retain
   source identity, URLs and revisions. Ambiguous/AI extraction remains curator review.
2. Search retrieves up to 2000 active published candidates, excluding already
   reviewed items (saved, positive or negative reviews, until explicit restore).
   Saved jobs and history remain separately accessible. Expired/review/rejected
   items are not live recommendations. The cap and
   source freshness/failures are returned, never concealed.
3. `matching.rank` applies category, explicit excluded role/industry/location/format,
   hard constraints and tri-state eligibility. Known salary/experience are compared
   only with known user values. Unknown experience is a caveat, not entry-level.
4. Role phrases and a small Georgian/English alias vocabulary provide local retrieval.
   Negated clauses are excluded from positive lexical evidence. Missing lexical role
   support with explicit career directions is insufficient information; matching city
   alone cannot stand in for the requested job. The vocabulary is deliberately limited.
5. The worker evaluates at most `SEMANTIC_CANDIDATES` unassessed candidates per durable job
   with Gemini, selected by lexical description overlap and deterministic points.
   Selected identities persist in the job checkpoint, so retries cannot silently
   expand the AI candidate set. The model reads minimized current preferences, bounded optional CV context,
   action/reason history (no private notes), and saved public titles. It judges
   nuanced/alternative roles and returns source/user quotes. It cannot override hard
   exclusions. The application maps strong/potential to fixed ranking floors 75/55;
   these are ranking policy, never confidence percentages. Deterministic unknowns
   downgrade a semantic strong match to potential.
6. Results persist per owner/context/vacancy revision. Manual searches reuse them
   immediately without synchronous external requests. Background and notifications
   read the same results. New context invalidates lookup; late old-context output
   cannot be attached to the new profile.

Classes: strong, potential, incompatible, insufficient_information. Eligibility is
separate. Positive notifications remain conservative: known eligible, sufficient
ranking points, positive class, current consent, not dismissed/already notified.
Candidates with unknown student eligibility can appear as potential search results
but do not automatically trigger alerts. This is a coverage limitation, not proof
that the person is ineligible. Internal scores are returned for existing clients.

Feedback events retain notes, reason, original public vacancy context/revision and
an idempotent client event ID. Dismiss hides that exact vacancy until restore.
Existing field/schedule/salary signals remain bounded (at most a few points), decay
over 90 days and apply only when no contradictory explicit dimension exists. A save
can add a small field signal, never hard constraints for every characteristic.
New reasons/notes are preserved without automatically banning a profession/company/
city. `reset-memory` clears derived weights; original feedback/saves/dismissals remain.

## Summaries, validation and safety

Summaries are general, separate from personalized explanations. Each ready summary
has overview/responsibilities/requirements/conditions/benefits/application sections
and explicit missing fields, in ka or en. Every statement must carry an exact
substring quote from one supplied source field. Source URL/original normalized text
remain available. Cache is keyed by vacancy revision/language/model/prompt; changed
content cannot retrieve an old revision's summary. Stale summary records remain
historical internally, but are not served as current.

Model JSON is validated by strict Pydantic contracts, candidate identity, language,
bounded output, source quote membership and user quote membership. Unsupported
positive judgments, empty summaries and incorrect missing-field claims fail.
Quote existence does not establish semantic entailment: an adversarial model could
misinterpret a valid quote. Independent groundedness/Georgian quality evaluation is
still required. Do not describe these checks as a full hallucination guarantee.

Prompts separate trusted instructions from all untrusted source/CV/user strings;
models receive no tools, credentials, recipients, publishing or account permissions.
Outputs cannot execute code or change consent. Display generated text as plain text.
Source extraction keeps existing per-fact quote repair and curator approval rules.

Existing Gemini configuration/free-tier confirmation is mandatory. Database budgets
reserve requests and a conservative token upper bound before calls, including failed
attempts. A global advisory lock, rate limits, one SDK attempt, provider timeout,
bounded candidate counts and caches control cost. Invalid output/provider errors
receive at most three attempts per durable job; unavailable/configuration/quota
states defer with bounded backoff. No paid model fallback or fabricated output.

Manual catalog searches work while Gemini is absent. Their AI state is disabled,
pending or deferred until a worker evaluates the relevant candidates; limited AI
budgets mean not every catalog candidate gets semantic evaluation. Summaries may
remain deferred with original information available. Live provider accuracy, quotas
and email delivery were not verified in this implementation phase.
