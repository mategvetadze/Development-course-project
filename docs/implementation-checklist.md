# CareerCards implementation — 2026-12-12

Baseline: `7744848` on `codex/implementation-prompts`, three prompt-document commits ahead of `main`. Implementation branch: `codex/careercards-student-product`, preserving that baseline. Pre-existing untracked `backend/sql/Development-course-project.code-workspace` is excluded. Lecturer reference is read-only. No applicable AGENTS.md found in either repository.

## Implementation order

1. Add canonical contracts, additive storage and a migration inspector/runner; preserve five-card metrics.
2. Add authenticated accounts, private versioned profiles, feedback memory, feed and notifications.
3. Add safe source fetchers, verified registry, durable jobs, bounded Gemini extraction and notification delivery.
4. Connect a Georgian responsive interface and curator operations to those APIs.
5. Run focused integration checks, existing CI commands, document actual evidence, push and open a PR.

## Requirement-to-code ledger

| Requirement | Implementation target | State |
|---|---|---|
| Existing publish/decide/reload/server timing/outbox | existing routers, metrics, StudentCardSet | preserve; smoke pending |
| Canonical categories, unknown eligibility, partial dates, provenance | opportunity contracts + migration 005 | pending |
| Accounts/Google login, private profiles, reset/delete | account service/router | pending |
| Shared versioned context, reversible feedback, ranking | matching service + profile/events tables | pending |
| Search/filter/sort/pagination/details/save/history | opportunity API + student workspace | pending |
| Source registry/connectors/SSRF/robots/dedup/freshness | sources service + source tables | pending |
| Durable leases/retries/idempotency/scheduling | jobs service + worker CLI | pending |
| Gemini SDK, project budgets/cache/strict validation | AI service + prompt files | pending; credentials unavailable |
| Separate prompt-design conversation | docs/prompts/runtime-handoff.md | pending handoff; no attached chat tool |
| Inbox/preferences/opt-in/email outbox/unsubscribe | notification service + settings UI | pending; sender unavailable |
| Curator drafts/provenance/approval/source/jobs | admin API + operations UI | pending |
| Georgian mobile-first shared theme and states | Next.js components + globals.css | pending |
| Clean install/upgrade event consistency/readiness | schema.sql + migration runner + health | pending |
| Architecture/setup/privacy/events/SLO | existing documentation, appended corrections | pending |
| Per-file commits/secret review/push/PR | Git history | in progress |
| Lab gate, 20+ cases/calibration, phone/PostHog reconciliation | separate testing chat/team | explicitly pending; never inferred from local smoke |

## External dependencies

No local `.env`/`.env.local` or relevant provider credentials were present at inspection. Requested development DATABASE_URL, Gemini key, exact PostHog ingestion key/region, Google OAuth client/callback, and sender credentials. No supplied database will be reset or used for destructive tests. SMTP sender transport is being prepared; receiving at Gmail and Google login remain separate operations.

Source access and current provider/free scheduling documentation will be verified during implementation. Production URL could not be opened by the web tool at initial inspection; canonical production UI is not yet established. No deployment is authorized by the PR instruction.

## Design direction

Current UI uses a narrow serif card prototype, English copy, isolated inline styles and no application navigation. Priorities: (1) connect navigation and real persisted state, (2) readable Georgian system typography and one semantic theme, (3) clear category/unknown/feedback states. Direction: quiet editorial student workspace, warm neutral surfaces, deep green primary actions, compact informational labels. Keep historical `02-design/prototype/` intact. Available redesign/design-code SKILL.md files reference supporting files/scripts that are absent locally; apply their accessible/token-driven rules and record unavailable gates honestly.
