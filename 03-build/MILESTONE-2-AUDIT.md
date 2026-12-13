# Milestone 2 - CareerCards quality audit

Audited 13 December 2026 by the Codex assistant at AS's request. This is a source-backed submission snapshot, not a lecturer's score or a certification of unperformed human tests. See the [complete Labs 1-10 ledger](../docs/course-requirements.md).

## Rubric evidence and actual status

Points below are the rubric maxima, not awarded points.

| Row | Requirement | Max | Evidence and current limit |
|---|---|---:|---|
| 1 | Live product | 1 | Railway root, health, readiness and latest-set HTTP 200; legacy English Jinja app. A real mobile-data journey on the updated public app is not recorded |
| 2 | Analytics dashboard | 1 | [Exact three-tile setup](analytics/dashboard-spec.md) ready; actual public share URL, logged-out verification and non-team event not supplied |
| 3 | Event schema | 1 | [Schema and actual reconciliation boundary](analytics/event-schema.md); six named events documented. Development outbox acknowledgements do not prove production PostHog Activity/counts |
| 4 | Eval set and results | 2 | [21 cases](evals/eval-set.md), [saved run](evals/results/run-1.md), [checks](evals/results/run-1-code-checks.md), [ten-output calibration pack](evals/calibration-pack.md). Raw independent ST/AS votes still missing |
| 5 | SLO sheet | 1 | [Target and actual window](reliability/slo-sheet.md): 90% within five minutes; production denominator 0, numerator 0, attainment N/A |
| 6 | Privacy and consent | 1 | [Actual/expanded data inventory and six threat answers](../07-legal/privacy-notice.md). Persistent legacy consent template fixed; deployment not verified |
| 7 | Pivot/persevere | 1 | Final [DECISIONS](../DECISIONS.md) line links readout, canonical experiment and saved run; retains curator approval |
| 8 | Quality band | 2 | Product-specific cases, ambiguity/adversarial checks, failure analysis and recorded counts exist. Full quality credit cannot be claimed with unverified production checks and absent raw human calibration |

## Evaluations: separate methods and missing human evidence

All 21 saved outputs have five deterministic checks. Eighteen pass all checks; 08, 20 and 21 fail deadline/uncertainty. The runner's five regression self-tests verify that the checker detects these faults; passing the self-tests does not make those outputs pass. The separate documented semantic regrade is 6/21 and is not interchangeable with deterministic success or a new provider run.

The frozen [calibration pack](evals/calibration-pack.md) gives ST and AS the same ten exact saved outputs with hashes, source inputs and one rubric. Historical reported agreements (7/10 and 6/10, later 8/10 and 8/10) are retained as historical team reports; without raw votes/times they cannot be independently reproduced. This assistant has not impersonated either judge or manufactured disagreements, scores or a new agreement percentage.

## Observed production state

The [machine-readable observation](analytics/production-observation-2026-12-13.json) records HTTP and a read-only transaction on the supplied Neon database. The latest set matches the live API. Fifteen decisions, eleven sessions and three completions exist, all marked development; nineteen development outbox rows are acknowledged. No personal or anonymous identifiers are included in this artifact.

Under the documented rolling-28-day production/non-internal filters, eligible completions and qualifying outcomes are both zero. The SLO is N/A. Provider acknowledgement is not independent PostHog query evidence. No development rows were relabelled or synthetic event sent to manufacture an external user.

Two live cards expired on 10 and 8 December; all five source URLs are generic board indexes. The [content review](content-review-2026-12-13.md) gives exact facts and publication requirements. Production curator credentials and grounded replacement detail pages were not supplied, so no replacement dates/listings are invented.

The old permanent notice says "Anonymous decisions only. No names or contact details." A more informative source paragraph inside the client root is replaced by rendering. The [updated template](../backend/app/templates/student.html) moves the explicit random-ID/choice/reason/time/Neon/PostHog EU/deletion explanation outside that root. Repository readiness is not proof that this copy is live.

## Completed corrections and remaining actions

| Action | State and concrete evidence |
|---|---|
| Read all available Labs 1-10 and map requirements | Done: [course ledger](../docs/course-requirements.md), including historical and human-only gaps |
| Remove known template remnants | Done: source-backed targets, hypothesis mapping, existing journal consolidations and explicit missing-record notes; no invented participant or personal work |
| Correct financial model and pricing conclusions | Done: [XLSX](../04-gtm/financials/model-12-month.xlsx), [CSV](../04-gtm/financials/model-12-month.csv), [analysis](../04-gtm/financials/unit-economics.md); original 152 formulas preserved, five guessed/two decided inputs, no observed conversion. Third pricing reply and editable hosted model remain open |
| Confirm professor access | Done: authenticated GitHub collaborator check for ZA-KIU returned HTTP 204 on 13 December. No new invitation is needed |
| Updated live app and physical phone walk | Open: owner says friend is running updated app; exact frontend URL, tester, mobile-data time, five decisions and final summary still required |
| PostHog share/Activity/reconciliation | Open: owner will send results. Need logged-out dashboard URL, exact event/properties, non-team evidence and same-window filtered counts on both sides |
| Consent and verified replacement cards live | Open: publish reviewed source-backed content and prepared copy; verify on actual deployed frontend |
| Independent ST/AS calibration | Open: both people independently record ten votes/times and compare judge, then calculate agreement from those raw records |
| Personal course records | Open: [individual inventory](../docs/individual-submission-evidence.md), three real prototype sessions, missing MG personal HW2 and AS third genuine observation cannot be supplied by assistant |
| Commit, merge and m2-quality | User authorizes per-file commits, normal merge and annotated tag of the final merged audit snapshot. A tag is a submission reference, not a claim that open rubric checks passed |
| Teams M2 form and chat | Each member submits the actual form after the tag; owner handles course actions. No form receipt or Teams post is claimed by this repository |

This ledger replaces the generic Before tagging instructions with audited states. Unperformed checks remain open rather than being ticked off. The final user report will state the actual PR/tag result after remote operations succeed; it will not equate TAGGED with a completed course submission.
