# CareerCards implementation ledger ? 12 December 2026

**16 December follow-up:** the stakeholder-requested bilingual workspace redesign is complete in source and locally verified. The current requirement map, changed contracts, additive migration **007**, test/CI results, scoped finish-review corrections and deployment handoff are in [UX implementation](ux-implementation.md). Its actual local inbox cadence/dedup/disable checks supersede the older local-inbox pending item below; external product-user email, hosted scheduling, interactive OAuth and course production/human evidence remain separate checks. The dated expansion ledger below is preserved as historical evidence.

Starting point: `7744848`, `codex/implementation-prompts`, three prompt-document commits ahead of `main`. Branch: `codex/careercards-student-product`. Pre-existing untracked `backend/sql/Development-course-project.code-workspace` is preserved/excluded. No applicable AGENTS.md was found; lecturer reference remained read-only. Stakeholder scope, not new research, authorizes expansion.

Implementation order was additive contracts/storage ? accounts/context/feed ? safe connectors/durable AI/email work ? connected Georgian student/admin UI ? focused verification/documentation ? branch push/PR. FastAPI remains the only backend.

## Requirement-to-code ledger

| Requirement | Actual implementation | State/evidence |
|---|---|---|
| Original publish/decide/reload/timing/outbox | existing routers, StudentCardSet, schema allowlist | Preserved; full backend suite and four browser checks passed; duplicate completion remains one |
| Categories/unknowns/partial dates/provenance | contracts.py, migration 005, legacy adapter | Implemented; contracts reject invented legacy eligibility/deadline and separate fee/prize |
| Accounts/private profiles/Google/reset/delete | accounts.py, routers/account.py, AccountPanel | Local registration/profile/save/delete walked; Google credentials configured, interactive OAuth pending |
| Shared versioned context/reversible feedback | matching.py, authoritative events + bounded inference | Isolation/idempotency/reversal/reconnection tests passed; explicit conditions override inference |
| Feed/search/filter/sort/pagination/details/save/history | routers/opportunities.py, StudentWorkspace | Connected; profile/saved reload/no-results walked, category rendering checked |
| Real registry/fetch/robots/SSRF/dedup/freshness | safe_fetch.py, connectors.py, sources.py | All six enabled targets yielded real detail evidence; jobs.ge refetch unchanged; LinkedIn import-only |
| Leases/retries/idempotency/scheduling | jobs.py, worker CLI, migration 006, opt-in Actions | Browser-independent pass completed; lease recovery/dedup tested; hosted schedule inactive |
| Gemini SDK/global limits/cache/validation | ai.py, provisional prompt files | Real structured explanation and extraction succeeded; failed attempts retain budgets, AI drafts require review |
| Independent prompt design | docs/prompts/runtime-handoff.txt | Handoff ready; no attached chat contacted; expert review explicitly pending |
| Inbox/preferences/opt-in/outbox/unsubscribe | notifications.py, routers/email.py, settings | Local consent/selection/dedup tested; one real authorized SMTP test accepted; inbox delivery and product-user mail walk pending |
| Curator publication/drafts/evidence/corrections/source/jobs | AdminWorkspace, CuratorForm, platform_admin.py | Connected protected operations; publication browser path passed; human review gate enforced |
| Georgian responsive shared theme/states | shared ui.tsx, globals.css, local licensed font | 375px/desktop/light/dark/focus walked; state contrast sampled, hardcodes/theme refs clean |
| Clean install/upgrade/readiness | schema.sql, migrations 005?006, scripts.migrate, health | Local target inspected/applied; production Neon inspected read-only; readiness verifies delivery guard column |
| Architecture/setup/privacy/events/SLO | existing docs updated with dated corrections | Current notice replaces anonymous-only claims; historical research/gates retained without fabricated proof |
| Per-file commits/secrets/push/PR | explicit-path incremental commits, ignored env | History audit found no multi-file implementation commits; credential scan clean; branch pushed and [draft PR #6](https://github.com/mategvetadze/Development-course-project/pull/6) opened |
| Lab gate/20+ cases/calibration/phone/PostHog reconcile | docs/testing-handoff.md | Pending separate testing/team work; local smoke is not evidence of production course success |

## Integration and operational boundaries

Supplied Google, Neon, exact EU PostHog, SMTP and Google OAuth settings are stored only in ignored local files. Tests use disposable loopback PostgreSQL; supplied Neon has not been migrated or used destructively. Gemini 2.5 rejected new-project generation; official free text pricing and successful actual generation supported configurable 3.5 Flash Lite on the owner's billing-disabled project. No paid fallback or billing activation.

All enabled source connectors collected a real detail; BTU recaps remain review drafts rather than invented open events. Source status differentiates blocked/partial/unsupported/disabled. Shared data survives quota/provider failures. Six runtime roles are ordinary code plus two model roles, not a coding-agent swarm. No independent prompt reviewer or customer study was fabricated.

Expanded canonical UI is Next.js; the existing Railway root was observed serving supported Jinja legacy UI. Hosted API/UI deployment, additive hosted migration, actual OAuth consent walk and scheduled worker activation were not performed. Callback correction, exact setup/env names and course/testing obligations are in docs/testing-handoff.md.

## Design review and focused gates

| Initial finding | Severity | Resolution |
|---|---|---|
| Prototype lacks connected navigation/private states | Major | Georgian workspace navigation, real API persistence and explicit loading/error/empty states |
| English/serif prototype presentation | Major | Self-hosted licensed Georgian font, semantic shared light/dark theme |
| Async detail modal loses trigger focus | Major | Explicit trigger restoration; browser Escape/focus check passed |
| Weak input boundary / wrapping narrow card actions | Minor | Semantic contrasting input borders; wrapping action groups with unbroken labels |

Hardcode lint: 7 files clean. Theme refs: 52 tokens resolved. State-aware rendered checks: 86 observations per light/dark sample passed. The kit sample-app accuracy suite was not treated as product verification; this is a focused implementation review, not an accessibility certification. No new research, production counts, human eval scores or teammate ownership invented.
