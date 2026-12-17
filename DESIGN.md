---
name: CareerCards
description: A quiet green workspace for a student's next career action.
colors:
  paper: "#f7f7f2"
  surface: "#ffffff"
  soft: "#edf1eb"
  ink: "#1c312a"
  muted: "#53645b"
  line: "#d1d9d2"
  control-border: "#778a7d"
  primary: "#216f59"
  primary-hover: "#165741"
  on-primary: "#ffffff"
  nav: "#eeeee7"
  nav-ink: "#194b3b"
  nav-muted: "#4c5e54"
  nav-selected: "#dce9dc"
  selected: "#e6f3e9"
  danger: "#a52c26"
  danger-soft: "#fff0ec"
  warning: "#82530c"
  focus: "#216f59"
  warm: "#f3ead5"
  overlay: "#102c25aa"
typography:
  headline:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.45
    letterSpacing: "0em"
  title:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "1.375rem"
    fontWeight: 650
    lineHeight: 1.5
  subheading:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "1.125rem"
    lineHeight: 1.5
  body:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "1rem"
    lineHeight: 1.65
  label:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "0.875rem"
    fontWeight: 600
  note:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "0.875rem"
    lineHeight: 1.65
  caption:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "0.75rem"
    lineHeight: 1.65
  brand:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "1.25rem"
    fontWeight: 750
    letterSpacing: "-0.025em"
  code:
    fontFamily: "ui-monospace, monospace"
    fontSize: "0.875rem"
    lineHeight: 1.7
rounded:
  radius-sm: "0.375rem"
  radius: "0.5rem"
  radius-lg: "1rem"
  badge: "0.25rem"
  segmented: "0.5rem"
spacing:
  space-1: "0.25rem"
  space-2: "0.5rem"
  space-3: "0.75rem"
  space-4: "1rem"
  space-5: "1.25rem"
  space-6: "1.5rem"
  space-8: "2rem"
  space-10: "2.5rem"
  space-12: "3rem"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.radius-sm}"
    padding: "0.65rem 1.05rem"
    height: "2.875rem"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.on-primary}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.radius-sm}"
    padding: "0.65rem 1.05rem"
    height: "2.875rem"
  button-secondary-hover:
    backgroundColor: "{colors.soft}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.radius-sm}"
    padding: "0.65rem 1.05rem"
    height: "2.875rem"
  button-ghost-hover:
    backgroundColor: "{colors.soft}"
  button-danger:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.danger}"
    rounded: "{rounded.radius-sm}"
    padding: "0.65rem 1.05rem"
    height: "2.875rem"
  button-danger-hover:
    backgroundColor: "{colors.danger-soft}"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.radius-sm}"
    padding: "0.65rem 0.75rem"
    height: "2.875rem"
  choice:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.radius-sm}"
    padding: "0.75rem"
    height: "3rem"
  choice-selected:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.primary}"
  navigation:
    backgroundColor: "{colors.nav}"
    textColor: "{colors.nav-muted}"
    rounded: "{rounded.radius-sm}"
    padding: "0.8rem 0.9rem"
    height: "3rem"
  navigation-current:
    backgroundColor: "{colors.nav-selected}"
    textColor: "{colors.nav-ink}"
  badge:
    backgroundColor: "{colors.soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.badge}"
    padding: "0.25rem 0.5rem"
  badge-selected:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.primary}"
  opportunity-row:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    padding: "1.5rem"
  saved-profile:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    padding: "0"
  language-selected:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.primary-hover}"
    height: "2.5rem"
    padding: "0.35rem 0.6rem"
  tag:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.ink}"
    rounded: "{rounded.radius-sm}"
    padding: "0 0 0 0.65rem"
---

# Design System: CareerCards

## Overview

**Creative North Star: "Calm Green"**

CareerCards is a calm student workspace for checking opportunities and returning to saved preferences. Light green-gray navigation sits beside warm neutral working surfaces. Controlled green accents identify actions and selection; clear Georgian type and visible controls carry the hierarchy.

The system stays light in both OS color schemes. Flat sections, modest corners and functional motion support repeated use on a phone or desktop. Saved information, uncertainty and recovery remain visible. Gradients, decorative badges, excessive card nesting and ornamental animation are outside this direction.

**Key Characteristics:**

- Light green-gray navigation and restrained green action accents.
- Warm neutral working surfaces with fine structural rules.
- Locally hosted Georgian-first typography shared by both languages.
- Native choices, explicit saved state and visible focus outlines.
- Compact responsive controls with room for real content.

## Colors

Warm neutral surfaces and a light green-gray navigation ground keep the accent controlled. Frontmatter records the shipped values in `app/app/globals.css`; `color-scheme: light` is intentional, with no OS dark palette or in-app theme toggle.

### Primary

- **Action Green** (`primary`): Main actions, links, native control accents and confirmed selection.
- **Deep Action Green** (`primary-hover`): Primary hover and selected language text.
- **On Green** (`on-primary`): Content on primary fills.
- **Selection Wash** (`selected`): Checked choices, removable tags and success surfaces.

### Neutral

- **Warm Paper** (`paper`), **Work Surface** (`surface`) and **Soft Sage** (`soft`): Page ground, editing/list surfaces and secondary fills.
- **Forest Ink** (`ink`) and **Quiet Ink** (`muted`): Reading text and supporting copy.
- **Structural Line** (`line`) and **Control Edge** (`control-border`): Section rules and stronger editable boundaries.
- **Navigation Mist** (`nav`), **Navigation Ink** (`nav-ink`), **Navigation Quiet** (`nav-muted`) and **Navigation Selection** (`nav-selected`): Light rail, current text, resting text and selected/hover fill.
- **Warm Wash** (`warm`): Available warm surface token; do not invent a new semantic state for it.
- **Dialog Scrim** (`overlay`): Modal backdrop only.

### Semantic States

- **Error Red** (`danger`) and **Error Wash** (`danger-soft`): Invalid input, destructive actions and errors.
- **Warning Amber** (`warning`): Unsaved state and source caveats.
- **Focus Green** (`focus`): Keyboard outline, distinguished from selection by its geometry.

**The Explicit State Rule.** Pair semantic color with a native checked state, text label or simple icon; color alone does not establish selection or success.

## Typography

**Body and Interface Font:** Noto Sans Georgian, then `system-ui, sans-serif`. `app/app/layout.tsx` loads `app/app/fonts/NotoSansGeorgian.ttf` through `next/font/local`, with weights 100-900, `display: swap` and `--font-georgian`. `--font-sans` supplies the shared Georgian/English family. The curator code editor uses `ui-monospace, monospace`.

### Hierarchy

- **Headline:** Page `h1`, 1.75rem, 700 weight, 1.45 line height, no extra tracking, maximum 34ch. At 48rem and below it becomes 1.6rem; authentication headings use 1.5rem.
- **Title:** General `h2`, 1.375rem, 650 weight, 1.5 line height. Search titles use 1.5rem desktop/1.25rem mobile; form section and opportunity titles use 1.125rem.
- **Subheading:** General `h3`, 1.125rem with 1.5 line height. Notification aside headings use 1rem.
- **Body:** 1rem/1.65, with paragraphs constrained to 70ch. Source descriptions use primary ink; supporting text uses muted ink.
- **Label and Note:** 0.875rem; field labels use 600 weight. Choice labels use 550 weight/1.55 and 700 when selected.
- **Caption:** 0.75rem for provenance, metadata and mobile navigation. Mobile opportunity facts use 0.8125rem.
- **Brand:** 1.25rem/750 with -0.025em tracking, reduced to 1.125rem in the mobile topbar.
- **Code:** 0.875rem/1.7, confined to technical editing. Numeric fields, counts and tables use tabular numerals where defined.

Headings balance and long content wraps; preserve native Georgian letterforms rather than forcing uppercase or extra tracking.

## Layout

The desktop shell pairs a sticky 13.5rem navigation rail with a flexible workspace; at 68rem the rail becomes 12rem. The topbar has a 4.5rem minimum height. The workspace stops at 82rem and starts with 2.25rem vertical/2.75rem horizontal padding. General content has a 90rem maximum; reading pages stop at 64rem. Profile, notification and CV sections stop at 52rem, account settings at 60rem, and authentication at 29rem.

Search uses one main column: a short saved-profile explanation, one primary search action and a compact secondary notification row. Forms use two columns when space allows. Facts start at four columns; choice groups use one, two or three columns. Use the frontmatter spacing scale, with fitted values for controls and rows. Prefer section rules and spacing over another nested card.

| Maximum viewport width | Adaptation |
| --- | --- |
| 86rem | Workspace padding becomes 2rem; filters use three columns with the first field spanning two. |
| 68rem | Workspace padding becomes 2rem 1.5rem; search and three-column choices stack; aside moves below a horizontal rule; facts become two columns. |
| 48rem | Rail becomes static two-column navigation with horizontal icon/label links; workspace padding becomes 1.25rem 1rem; forms and choices stack; opportunity rows use 1rem padding. |

The header uses a single account-avatar menu and compact language buttons. Account actions support arrows, Home/End, Escape, outside dismissal and focus return. Account navigation is not duplicated in the rail; the retained academic five-card journey is linked in the footer. Long labels and source titles wrap, grid children use `min-width: 0`, and search/save controls reflow. Skip navigation and view-change heading focus lead into the workspace; scroll padding and control margins reserve 2rem above and 7rem below.

## Elevation & Depth

Paper, white working surfaces, soft fills and 1px rules provide flat hierarchy. Ordinary forms, search areas and opportunity rows have no shadows.

**Shadow Vocabulary:** `--shadow-overlay: 0 1.25rem 4rem #12281f33` lifts native dialogs over `overlay`. Dialogs stop at 46rem, remain inset by 1rem on narrow screens and scroll within 90dvh.

**The Reserved Lift Rule.** Reserve the overlay shadow and scrim for modal interruption; ordinary work stays on flat bordered surfaces.

## Shapes

Controls, choices, tags and navigation links use 0.375rem corners; working surfaces and list containers use 0.5rem; dialogs use 1rem. Badges use 0.25rem. Segmented controls and the brand mark use 0.5rem. Avatars, session dots and spinners retain circular geometry.

Structural and control borders are 1px. Keyboard focus uses a 3px solid green outline with a 3px offset; native choice focus repeats around the full clickable label. Keep focus visible outside clipped or scrolling areas.

## Components

### Buttons

**Character:** Direct actions with a stable minimum height. Primary, secondary, ghost and danger variants use a 2.875rem minimum, 0.375rem corners and 0.65rem 1.05rem padding; small variants keep the height with 0.875rem text and 0.5rem 0.75rem padding. Frontmatter heights describe minimums, not fixed boxes. Primary hover deepens green; secondary/ghost hover uses soft sage; danger hover uses error wash. The shared active state uses selection wash, subject to variant hover specificity. Disabled/busy buttons disable activation and use 0.65 opacity; busy adds `aria-busy` and a spinner. Focus follows the shared outline.

### Fields and Password Reveal

**Character:** Familiar native editing with visible labels. Inputs, selects and textareas use white surfaces, control edges, a 2.875rem minimum and 0.65rem 0.75rem padding. Labels, hints and errors are linked by IDs; `aria-invalid` and error text support the red edge. Disabled fields use soft sage. Password reveal occupies the field's right edge, reserves 3.25rem input padding and has a named, pressed-state button with a 2.75rem minimum width. Switching visibility preserves the same input value.

### Choices and Tags

**Character:** Explicit selection with useful context. Native radios/checkboxes remain visible within full clickable labels, with 3rem minimum height and 0.75rem padding. Selected choices add green edge, wash and stronger label weight; hover strengthens the edge. Focus surrounds the label; disabled choices use a soft fill and retain readable text.

Tag entry combines a native searchable datalist, free text and an Add action. Enter, Add and leaving a non-empty field commit an item. Tags wrap in a list with individual labeled remove buttons and 2.75rem removal targets. Location choices distinguish not decided, any location and selected cities; city tags appear for the specific selection. Salary accepts typed values alongside explicit 100 GEL increment and decrement actions.

### Navigation and Language

**Character:** A light, stable workspace anchor. Four rail links use real destinations and `aria-current`, a 3rem minimum, 0.8rem 0.9rem padding and selected green-gray fill. Mobile links form two columns with horizontal icons and labels. Language selection uses compact 2.5rem minimum buttons with full accessible language names and `aria-pressed`; selected state adds wash, deep green and 700 weight. The account menu holds identity, account settings and sign out. Shared hover, active and focus states remain visible. Georgian is the initial language and later selection persists.

### Opportunities and Source Evidence

**Character:** Readable rows, not competing cards. Opportunity lists share one white bordered container. Rows use 1.5rem padding desktop and 1rem mobile, title/organization, factual metadata, match explanation and explicit actions. General listing summaries remain separate from personal match reasons. Summary previews label AI output or original-listing excerpts; expanded summaries expose source quotes and missing information. Original descriptions remain available. Loading, unavailable summaries and retry are distinct from an empty successful result. Weekly course cards retain the same surface and type system.

### Saved Preferences, CV and Notifications

**Character:** Saved information beside the action that uses it. Manual search states that it uses the saved profile; the existing profile navigation supplies editing. Future notification settings remain a secondary row. Form sections use rules and native disclosures rather than repeated card shells. A visible save state distinguishes unsaved edits.

CV selection is optional and available before the initial save. The CV section precedes consent and the final Save profile action. A selected file stays in memory until that action saves necessary profile changes and then sends raw PDF/DOCX bytes. Partial failure retains the saved profile and selected file for retry; replacement and confirmed deletion remain. The UI states the 5 MB limit and unsupported scanned-document OCR. AI personalization and CV context sharing remain independent opt-ins, with visible free-tier data-use disclosure and expandable details.

Notification settings hide irrelevant controls when off, show time/timezone for daily cadence, and keep quiet hours and other less common controls in a disclosure. Existing weekly preferences remain compatible. Email availability and verification are shown with the channel; unavailable transport cannot be enabled as though operational. One save-status message sits beside Save changes. Saved settings do not prove transport or worker availability.

### Feedback, Badges and Dialogs

**Character:** Functional state without decoration. Notices pair text and a simple icon on neutral, success or error fills. Badges are short semantic labels with 0.25rem corners, not ornaments. Loading uses an announced state and restrained spinner; reduced motion disables animation and transitions. Native dialogs provide a titled interruption, close controls and contained scrolling; destructive actions require their existing confirmation flow.

Routine vacancy feedback uses a compact eight-second live status. Save bookmarks and removes a job from unreviewed results; Suitable records positive feedback without bookmarking; Not interested opens explicit rejection with a reason/comment and clears any bookmark. Reviewed items remain in existing history. The summary refresh icon checks cached status, with a localized name, tooltip and disabled loading state; it does not promise regeneration. Saved rows omit ranking commentary and expose details, unsave, rejection and the original link.

## Do's and Don'ts

### Do:

- **Do** use `primary` (#216f59) for main actions and selection, supported by text, native checks or icons.
- **Do** use local Noto Sans Georgian through `--font-sans` and preserve the language selected by the user.
- **Do** retain the 2.875rem general control minimum and 3px focus outline with a 3px offset.
- **Do** keep mobile navigation in two columns and reflow long Georgian and English labels.
- **Do** separate manual matching, future notification settings, listing summaries and personal match explanations.
- **Do** keep unknown, unrestricted and explicitly selected preferences distinct.

### Don't:

- **Don't** add dark-green navigation, an automatic dark theme, gradients or repeated nested cards.
- **Don't** use color alone for checked, saved, error or current-page state.
- **Don't** apply the modal shadow to ordinary work surfaces.
- **Don't** require a CV or external AI consent for basic profile matching.
- **Don't** equate saved notification preferences with verified delivery or opening a source with applying.
- **Don't** replace missing source facts with inferred claims or hide recoverable failures as empty success.
