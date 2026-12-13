# Milestone 2 — CareerCards Quality Audit

**Date:** 13 December 2026  
**Product:** CareerCards  
**Team:** Prometheus

## Milestone 2 checklist

| Row | Requirement | Points | Evidence and status |
|---|---|---:|---|
| 1 | Live product | 1 | Railway student page displays five job cards. A current mobile-data journey still requires confirmation. |
| 2 | Analytics dashboard | 1 | Shareable PostHog dashboard and non-team event require production verification. |
| 3 | Event schema | 1 | Six event names are documented. Production Activity confirmation remains pending. |
| 4 | Eval set and results | 2 | 21 cases, executable checks, judge rubric, recorded outputs and failure analysis. |
| 5 | SLO sheet | 1 | 90% of real completions within five minutes over 28 days. |
| 6 | Privacy notice and consent | 1 | Data inventory and six threat questions documented. Existing live notice observed; explicit consent wording requires confirmation. |
| 7 | Pivot or persevere | 1 | Decision recorded at the bottom of DECISIONS.md with three evidence files. |
| 8 | Quality band | 2 | Product-specific documentation, negative and ambiguous cases, agreement figures, failure groups and measurement count. |

## Evaluation evidence

- [Evaluation set](evals/eval-set.md)
- [First evaluation run](evals/results/run-1.md)
- [Deterministic code checks](evals/results/run-1-code-checks.md)
- [SLO sheet](reliability/slo-sheet.md)
- [Privacy notice](../07-legal/privacy-notice.md)
- [Event schema](analytics/event-schema.md)
- [Field-week readout](analytics/break-readout.md)
- [Experiment 1](experiments/experiment1.md)

## Quality findings

All 21 recorded AI outputs were evaluated using five deterministic
checks.

18 of 21 cases passed all checks. Cases 08, 20 and 21 failed
the deadline and uncertainty check.

The model must preserve partial deadlines, identify relative dates
as ambiguous and never invent unsupported information.

The roadmap decision is to maintain curator approval and improve
the prompt before increasing AI authority.

## Reliability

The SLO target is 90% of real users completing their five-card
journey within five minutes, measured over a rolling 28-day window.

The indicator is ms_total on student_completes_card_set.

The documented experiment contains zero confirmed external
completions. Therefore, SLO attainment is currently N/A.

## Production observation

The public Railway page was accessible on 13 December 2026.
Five cards and Apply/Skip controls were visible.

Two displayed deadlines had already passed:

- Junior QA Intern: 10 December 2026.
- Data Assistant Intern: 8 December 2026.

The curator should verify or replace expired listings.

The displayed privacy message was:

"Anonymous decisions only. No names or contact details."

This desktop observation does not establish a completed
mobile-data journey or verified production analytics.

## Before tagging

1. Confirm the full production journey on mobile data.
2. Verify the public PostHog dashboard and real non-team event.
3. Confirm exact event names in PostHog Activity.
4. Reconcile PostHog and database counts.
5. Confirm the live consent statement and privacy inventory.
6. Review the independent human and judge grading records.
7. Commit the final verified changes.
8. Push the m2-quality tag and submit the Teams M2 form.

The evaluation files are complete, but final production verification
and submission remain the responsibility of the team.