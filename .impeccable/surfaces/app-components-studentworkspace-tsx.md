---
version: 1
slug: "app-components-studentworkspace-tsx"
primary_target: "app/components/StudentWorkspace.tsx"
related_targets: ["app/components/AccountPanel.tsx","app/app/globals.css"]
---

# CareerCards workspace redesign

Mode: Operate. Audience, capabilities and constraints: PRODUCT.md. User chose quiet-green in the local visual decision round. Preserve real source content, private ownership and course five-card contracts.

## Direction contract

**THESIS:** A student can find current matches from saved conditions and independently opt into future updates, without confusing either action with profile editing.

**OWN-WORLD:** Light green-gray navigation (#eeeee7), warm off-white ground (#f7f7f2), white work surfaces and dark ink. Green #216f59 identifies primary action/selected state; success, warning and error use explicit text and symbols. Native radios and checkboxes remain visible inside full clickable choice labels. This supersedes the former dark rail following the owner's 17 December redesign brief.

**STORY:** Read account and saved-profile state, choose Find matching opportunities, inspect real results or a recoverable empty/error state, and separately configure future inbox/email notifications.

**FIRST VIEWPORT:** Slim branding/language/avatar-menu header; 216px light navigation rail with four destinations. One saved-profile explanation leads to Find matching jobs; automatic notifications use a quiet inline status/manage row. Mobile retains two columns of labeled navigation. Account actions live in the header menu; the academic five-card journey is linked in the footer. Auth has separate centered login/register pages without the workspace rail.

**FORM:** User picked grounded direction 1 (quiet-green), over assigned grounded direction 3, following seed:e8c8bc133a99bf87. Cultural anchor: a calm student study/planning space. The signature is the pinned saved-profile summary echoed in explicit checked choice controls. Catalog bitmap, event catalog, record sleeve, boarding pass, grid specimen and split-flap systems were declined for audience identification/product clarity; retain their discipline of scanable facts and consistent state without their ornament or controls. Build path: code; approved sketch .impeccable/mocks/decision/quiet-green.html.

**FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

Implementation coverage: complete EN/KA interface; Georgian default with persistent selection; actual session state; sectioned profile preserving all existing fields; explicit manual saved-profile search; independent notification opt-in/frequency; actual daily inbox/email timing and dedup; honest worker/transport limitations. No shipping imagery is needed for this working product surface.
