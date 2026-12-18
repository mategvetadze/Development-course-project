# Frontend implementation handoff — 17 December 2026

This records the earlier redesign phase. For the subsequent owner-requested
refinement, targeted backend corrections and current verification, see
[UI/UX refinement report](UI_UX_REFINEMENT_REPORT.md). Its behavior supersedes the
header, CV-saving, feedback and notification presentation described below.

Branch: `codex/career-workspace-ux`. Local implementation, not a production release.
No commit, push, merge, deployment, hosted migration or paid resource was created.
Original untracked skills/configuration/workspace files remain untouched.

## Delivered behavior

| Area | Implemented behavior |
|---|---|
| Visual system | Light warm work surfaces, light navigation, restrained green actions, consistent fields and states, local Noto Sans Georgian; system dark preference no longer turns the working interface dark green |
| Navigation | Four primary destinations; weekly five cards and account in secondary navigation; actual session initialization/error/guest/authenticated state |
| Authentication | Dedicated `/login` and `/register`, accessible eye control per password field, local confirmation validation and supported `password_confirmation` payload; recovery only in login context; reset challenge also requires confirmation |
| Profile | Saved versioned context, education/professional context, original natural-language career preferences, desired/excluded roles, skills/languages, existing categories/constraints/exploration and all prior fields retained |
| Tags/location | Native searchable suggestions plus free entry, duplicate prevention, Enter/Add/remove, up to ten cities, explicit `unknown`/`any`/`specific` location modes; any is not represented by an ambiguous empty list |
| Salary/experience | Salary buttons add/subtract 100 GEL with unrestricted whole-number manual input; 550 remains valid. Empty experience stays null rather than becoming zero |
| CV | Session-owned raw PDF/DOCX upload, replacement, status refresh, bounded processing polling, parser/HTTP failure distinction, OCR explanation and confirmed deletion; no private extracted text/download link exposed |
| Consent/privacy | General AI and CV-to-Gemini consent are separate, opt-in controls saved with profile. Displayed privacy notice describes encrypted extraction, discarded originals, private notes/history and consent boundaries |
| Discovery | Primary action POSTs `/api/me/searches`; compatibility feed reads shared evaluated results and supplies saved state/provenance/pagination. Collected catalog is identified honestly; partial, missing profile, context change, failed and empty states are distinct |
| Cards/details | Shorter factual rows, unknown facts preserved, match reasons/caveats separate from source summary, selected-language summaries with exact source excerpts/missing facts; original description remains accessible; no confidence percentages/internal point breakdown |
| Saved/feedback | One saved-jobs heading/list, remove/save, details/original link, empty recovery, expanded dismissal reasons and optional private notes; idempotent event IDs retained for retries |
| Notifications | Master preference, immediate/daily choices, editable daily time/IANA timezone, independent inbox/email, verification explanation/request/status refresh, preserved weekly legacy choice and quiet hours; saved preference is distinct from operating transport/worker |
| Languages/accessibility | Persistent EN/KA button group with `aria-pressed`, localized interface/errors/summary language requests, native forms/dialogs, labeled icon actions, visible focus, unsaved-change guard, reduced motion and reflow |

No live data was replaced with fixtures. Browser fixtures use isolated local
accounts/opportunities and are visibly synthetic. Original employer/vacancy/source
text and user-entered career preferences are preserved rather than claimed translated.

## API and backend boundary

Used existing account/session/configuration/locale, profile, CV, catalog search,
opportunity/feed/detail/summary, feedback, notification-preference/inbox/read and
email-verification endpoints. Cookie credentials and `X-Requested-With` remain.
File requests override JSON Content-Type and send File bytes, with a longer timeout.
New response error mapping suppresses unknown internal messages/validation payloads.

No backend business logic, contract, schema or infrastructure was changed.
`backend/tests/live_server.py` alone gained migration 008 and a fresh test-only
encryption key so the existing disposable browser fixture can exercise the audited
features. These are test-harness corrections, not deployed backend corrections.

Weekly cards are retained because `docs/course-requirements.md` Labs 5/7/9 and
`03-build/analytics/event-schema.md` explicitly depend on the five-decision metric.
The anonymous consent, curator publication and completion analytics flow is preserved.

## Essential verification

- `npm.cmd run typecheck`: passed after the final application edits.
- `npm.cmd run lint`: passed, no ESLint findings. Existing Next lint deprecation
  and multiple-lockfile root warnings remain tooling notices.
- `npm.cmd run build`: passed after the final application edits. The local smoke
  build targeted `NEXT_PUBLIC_API_URL=http://127.0.0.1:55440`; rebuild with the intended
  backend origin for another environment. No production deployment occurred.
- `npm.cmd test`: 18 passed, one optional real-HTTP unit test skipped. Actual HTTP
  browser integration is covered separately below.
- Playwright/installed Edge against real isolated local FastAPI/PostgreSQL:
  registration/confirmation/reveal, profile persistence, location modes/tags,
  550 GEL and 100 GEL changes, null experience, DOCX upload/failed replacement/delete,
  daily time/timezone persistence, saves and rejection notes, search/empty/failure,
  notification opt-in/pause/inbox dedup, EN/KA persistence/reflow, and preserved
  curator/five-card completion/reload/outage paths were executed.
  The final production-build run completed **8 passed, 0 failed** with exit code 0.
  Local evidence is in ignored `app/test-results/frontend-final.json`.
- Raw upload boundary: a full 5 MiB invalid PDF traveled through the actual Next
  `/service` rewrite and reached the backend parser (HTTP 200, `status: failed`).
  This verifies transport capacity, not document validity or hosted proxy limits.
- Desktop/mobile screenshots reviewed in both interface languages. Additional
  fresh captures wait for account/CV/inbox state and fonts. No page errors in the
  targeted capture walk; sampled 375/768/1440px layouts did not overflow.
- Structured ready-summary rendering/source quote layout was checked with an
  explicitly synthetic response. Real pending/deferred service states use the
  actual summary endpoint. No live AI quality result is claimed.
- UI/UX Pro Max consulted for the design system; Impeccable rendered critique and
  focused Web Design Guidelines review informed corrections. Mechanical detector
  returned `[]`. Independent Impeccable finish reviewer returned **ship at the
  reviewed frontend design/code scope**, with no P0/P1 finding. This is not a full
  accessibility, security or production certification.

During iterative development, an unchanged disposable server eventually reached
its five-uploads-per-hour limit. The UI correctly showed the rate-limit error;
earlier lifecycle checks passed. The final production-build browser run uses a
fresh isolated fixture, preserving the actual limit rather than weakening it.
The initial restricted Windows run also stalled during helper-process teardown
after all eight assertions passed. A final run with local process-management access
closed normally; no application or backend runtime changes were required.
The local API/frontend fixture servers were closed. Only the three exact synthetic
schemas created by this frontend session were removed after verifying their test
accounts; unrelated schemas and the public database contents were preserved.

## Changed files

- Design: `DESIGN.md`, `.impeccable/design.json`, existing workspace surface brief,
  `app/app/globals.css`.
- Routes: new `app/app/login/page.tsx`, `app/app/register/page.tsx`; updated privacy page.
- Components: AuthPanel, StudentWorkspace, ProfileForm, SearchWorkspace,
  OpportunityView, NotificationSettings; new PasswordField, TagInput, CVManager,
  VacancySummary.
- Client/types/copy: `app/lib/api.ts`, `platform.ts`, `locale.tsx`, `translations.ts`.
- Verification: updated `app/e2e/workspace.spec.ts`, new `frontend.spec.ts` and
  synthetic `cv-fixture.ts`; updated disposable backend fixture as described above.
- Handoff: this report and `docs/frontend-progress.md`. Local screenshots/scripts
  are ignored test artifacts, not product assets or private uploads.

## Remaining limits and independent audit scenarios

1. Hosted migration 008, stable encryption key, continuously operating worker,
   provider quota and configured/verified email transport remain external setup.
   No saved setting alone proves future delivery.
2. Google OAuth, real email verification/reset/inbox delivery and successful live
   English/Georgian semantic output require independent configured-environment walks.
   A queued/accepted email is not proof of inbox delivery.
3. Check multi-session context conflicts, upload/delete races, session expiry,
   changing language while requests are in flight, time zones/DST/quiet-hour edges,
   actual device/screen-reader interaction and 200% zoom. This phase sampled the
   principal states; it did not perform a comprehensive security/a11y audit.
4. Evaluate summary groundedness and Georgian/English wording independently with
   real outputs. Pending summary polling is bounded and cannot replace a worker.
5. Recheck 5 MiB upload/long request limits at the intended deployed reverse proxy.
   Scanned-document OCR remains unsupported; differing server-configured limits
   may reject a file that fits the default UI limit.
6. Optional design follow-up: secondary mobile course/account navigation consumes
   first-screen space, retained for discoverability and academic requirements.
7. Do not reinterpret local browser automation as real user research, phone/mobile-
   data evidence, course grading, live analytics reconciliation or production readiness.
