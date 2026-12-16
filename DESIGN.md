---
name: CareerCards
description: A quiet green workspace for a student's next career action.
colors:
  paper: "#f6f5ef"
  surface: "#ffffff"
  soft: "#edf1eb"
  ink: "#1c312a"
  muted: "#53645b"
  line: "#d1d9d2"
  control-border: "#778a7d"
  primary: "#216f59"
  primary-hover: "#165741"
  on-primary: "#ffffff"
  nav: "#153b35"
  nav-ink: "#f2f7f1"
  nav-muted: "#bdd3c8"
  nav-selected: "#2b6555"
  selected: "#e6f3e9"
  danger: "#a52c26"
  danger-soft: "#fff0ec"
  warning: "#82530c"
  focus: "#a75b0b"
  overlay: "#102c25aa"
typography:
  headline:
    fontFamily: '"Noto Sans Georgian", system-ui, sans-serif'
    fontSize: "2rem"
    fontWeight: 700
    lineHeight: 1.45
    letterSpacing: "-0.02em"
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
  radius: "0.75rem"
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
    padding: "1rem"
    height: "3.5rem"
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
    padding: "1.75rem"
  saved-profile:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    padding: "0 0 1rem"
---

# Design System: CareerCards

## Overview

**Creative North Star: "Quiet Green"**

CareerCards takes its character from a calm student study and planning space. Deep green navigation anchors warm paper and clean work surfaces. Clear type, visible controls and a restrained hierarchy give saved preferences and the next useful action room to stand out.

The selected code-led direction treats state as part of the design: saved information stays beside the action that uses it, checked choices retain native controls, and feedback combines text with a simple symbol. Georgian and English share one locally hosted type family; Georgian is the first-visit language and a later selection persists. The interface uses flat tonal layers, modest corners and functional motion. Gradients, decorative badges, excessive card nesting and ornamental animation are outside this direction.

**Key Characteristics:**

- Deep green navigation and one green action/selection family.
- Warm paper, clean work surfaces and fine structural rules.
- Georgian-first typography with room for both interface languages.
- Native choices, explicit saved state and visible warm focus outlines.
- Flat, responsive work areas with restrained rounding and motion.

## Colors

The palette pairs warm, slightly green neutrals with forest green action and navigation roles; red, amber and warm brown communicate specific states.

### Primary

- **Action Green** (`primary`): Primary actions, links, native control accents and confirmed selection.
- **Deep Action Green** (`primary-hover`): Primary button hover.
- **On Green** (`on-primary`): Text and icons on a primary fill.
- **Selection Wash** (`selected`): Checked choice backgrounds, saved badges and success surfaces; keep the native check and text visible.
- **Navigation Forest** (`nav`), **Navigation Light** (`nav-ink`), **Navigation Sage** (`nav-muted`) and **Navigation Selection** (`nav-selected`): Rail ground, current/hover text, resting text and current/hover background respectively. These roles remain stable in both OS color schemes.

### Neutral

- **Warm Paper** (`paper`): Page ground and the form save bar.
- **Work Surface** (`surface`): Inputs, search work area, list container and dialogs.
- **Soft Sage** (`soft`): Secondary hover, neutral notices and segmented-control ground.
- **Forest Ink** (`ink`): Headings, labels and primary reading text.
- **Quiet Ink** (`muted`): Supporting copy, facts and field hints.
- **Structural Line** (`line`): Sections, rows and surface boundaries.
- **Control Edge** (`control-border`): Stronger input, choice and default-button boundaries.
- **Dialog Scrim** (`overlay`): Modal backdrop only; its alpha is intentional.

### Semantic States

- **Error Red** (`danger`) and **Error Wash** (`danger-soft`): Destructive actions, invalid input and error notices.
- **Warning Amber** (`warning`): Unsaved profile state and source caveats.
- **Focus Ochre** (`focus`): Keyboard outline, distinct from the selected-green family.

Frontmatter records the default light values from `app/app/globals.css`. The following values replace their corresponding roles under `prefers-color-scheme: dark`; roles absent from the table retain their light values. There is no separate in-app theme toggle.

| Role | OS dark value |
| --- | --- |
| paper | `#14231d` |
| surface | `#1c3027` |
| soft | `#253c31` |
| ink | `#f0f4e9` |
| muted | `#c2cec1` |
| line | `#4c6355` |
| control-border | `#839a8b` |
| primary | `#a0dfba` |
| primary-hover | `#b9edce` |
| on-primary | `#123422` |
| selected | `#2b4f3b` |
| danger | `#ffc0b4` |
| danger-soft | `#4a2824` |
| warning | `#f3d28a` |
| focus | `#efc477` |

**The Explicit State Rule.** Pair semantic color with the native checked state, a text label or a simple icon; green alone does not establish selection or success.

## Typography

**Body and Interface Font:** Noto Sans Georgian, then `system-ui, sans-serif`. `app/app/layout.tsx` loads `app/app/fonts/NotoSansGeorgian.ttf` locally with `next/font/local`, `display: swap`, weights 100–900 and the `--font-georgian` variable; `--font-sans` uses that variable. One variable family supports the Georgian and English interface without a decorative display face. The curator code editor alone uses `ui-monospace, monospace`.

### Hierarchy

- **Headline**: Page `h1`, 700 weight, the `headline` scale and a 34ch maximum measure. At 48rem and below its size becomes 1.6rem. Balanced wrapping and `overflow-wrap: anywhere` accommodate long headings.
- **Title**: Section `h2`, 650 weight and the `title` scale. Opportunity titles share this size and weight, becoming 1.2rem at 48rem and below.
- **Subheading**: `h3` uses the `subheading` scale; its weight follows the native heading default. The notification aside uses this smaller size for its `h2`.
- **Body**: The `body` scale, with paragraphs constrained to 70ch. Supporting paragraphs use `muted`; detailed source text uses `ink`.
- **Label and Note**: The `label` and `note` scales distinguish control names from hints. Choice labels use 550 weight and 1.55 line height; a selected choice uses 700 weight. Strong emphasis and legends use 650 weight.
- **Caption**: The `caption` scale supports email detail, source explanation and footer metadata. Mobile navigation uses 0.6875rem with 1.5 line height.
- **Brand**: The `brand` scale keeps the CareerCards wordmark compact. Keep the name unchanged in either language.
- **Code**: The `code` scale is confined to editable technical content. Tables and result counts use tabular numerals.

## Layout

The desktop shell uses a 14rem navigation rail and a `minmax(0, 1fr)` workspace. The surface shell follows a topbar with a 5.25rem minimum height; the general content maximum is 90rem. Workspace padding starts at 2.75rem vertically and 3rem horizontally. Search uses a flexible main column, a 17rem future-notification aside and a 2rem gap. Profile, notification and account forms stop at 60rem; account authentication stops at 32rem.

The observed spacing rhythm is the frontmatter `space-*` scale. Layout also uses exact fitted values where the implementation needs them: 1.75rem surface/row padding, 0.65rem control padding and 0.45rem label-to-field gaps. Use structural lines and generous section spacing before adding another surface. Form fields are two columns at wide widths; choices use one, two or three columns according to the real group. Opportunity facts start at four columns.

| Maximum viewport width | Shipped adaptation |
| --- | --- |
| 86rem | Workspace padding becomes 2rem; discovery aside becomes 15rem with a 1.5rem gap; filters become three columns, with the first field spanning two. |
| 68rem | Rail becomes 12rem; discovery stacks; facts become two columns; three-column choices stack; header padding becomes 1rem 1.5rem. |
| 48rem | Rail becomes a wrapping navigation strip; workspace padding becomes 1.25rem 1rem; surfaces and rows use 1.25rem padding; filters become two columns; forms and all choice groups become one column; primary search and save actions fill available width. |

Long labels, source titles and email addresses wrap; flex and grid children use `min-width: 0`. Navigation keeps real links and current-page semantics. The skip link and view-change heading focus give keyboard users a direct route into the work area. Scroll padding and focusable-control scroll margins reserve 2rem above and 7rem below.

## Elevation & Depth

The workspace is flat: paper, work surfaces, soft fills and 1px rules establish hierarchy. Search, list rows, notices and forms do not use card shadows. The only recurring shadow belongs to a modal dialog.

**Shadow Vocabulary:** `--shadow-overlay: 0 1.25rem 4rem #12281f33` lifts the native dialog over the `overlay` backdrop. Dialogs have a 46rem maximum width, a viewport inset of 1rem on either side and a 90dvh maximum height with internal scrolling.

**The Reserved Lift Rule.** Reserve `--shadow-overlay` and the scrim for modal interruption; ordinary work stays on flat bordered surfaces.

## Shapes

Controls and choices use `radius-sm`; work surfaces, opportunity-list containers and weekly cards use `radius`; dialogs use `radius-lg`. Badges use the smaller `badge` value, and segmented controls use `segmented`. The brand mark also uses the segmented radius. Circular avatars, session dots and progress spinners retain their actual circular geometry.

Structural and control borders are 1px. A control edge uses `control-border`, while sections and list rows use `line`. Keyboard focus uses a 3px solid `focus` outline with a 3px offset. Choice labels repeat the outline around the full clickable label when their native input receives `:focus-visible`.

## Components

### Buttons

**Character:** Direct, readable actions with a stable control height.

Primary, secondary, ghost and danger variants share a 2.875rem minimum height, `radius-sm`, 1px border, 0.65rem 1.05rem padding and 1.5 line height. Component `height` entries in frontmatter describe minimum heights, never fixed boxes. Small buttons retain that minimum height while using 0.875rem text and 0.5rem 0.75rem padding. Content aligns inline with a 0.5rem gap; icons are 1.25rem squares.

Primary buttons use `primary`/`on-primary`, 650 weight and `primary-hover` on hover. Secondary buttons use `surface`/`ink` with `control-border`; hover changes to `soft` with a `primary` edge. Ghost buttons begin transparent and gain the shared secondary hover. Danger buttons retain a surface ground with a `danger` label and edge; hover uses `danger-soft`. The shared `button:active` rule uses `selected`; a simultaneously matching variant hover retains its higher-specificity hover fill. Focus uses the global outline. Disabled or busy buttons use 0.65 opacity and a not-allowed cursor; busy also disables activation, sets `aria-busy` and adds the progress spinner.

### Fields

**Character:** Familiar native editing with visible labels and useful guidance.

Inputs, selects and textareas fill their available width, keep a 2.875rem minimum height and use `surface`, `ink`, `control-border`, `radius-sm` and 0.65rem 0.75rem padding. Placeholder and hint text use `muted`. `Field` connects labels, hints and error text with generated IDs; invalid inputs receive `aria-invalid` and a `danger` border. Disabled inputs/selects use `soft`. Focus uses the shared outline. There is no special field hover or pressed treatment; textareas resize vertically.

### Choices

**Character:** An explicit native selection inside a full clickable label.

`Choice` keeps its native radio or checkbox visible at 1.2rem, with `primary` as its accent. The label has a 3.5rem minimum height, 1rem padding, a 0.8rem content gap, `radius-sm` and a `control-border` edge. Hover changes the edge to `primary`. Checked choices use `selected`, a `primary` edge, a 700-weight green label and an added check icon. The native state carries checkbox/radio meaning; descriptions are connected with `aria-describedby`. The entire label gains the focus outline via `:has(input:focus-visible)`. Disabled choices use 0.65 opacity and a not-allowed cursor; disabled fieldsets preserve native disabled behavior. There is no separate CSS pressed fill.

### Navigation

**Character:** A quiet, constant location marker.

Desktop links use a 3rem minimum height, 0.8rem 0.9rem padding, `radius-sm` and `nav-muted` text on `nav`. Hover and `[aria-current=page]` use `nav-selected` and `nav-ink`; the current link adds 650 weight and thicker icon strokes. Focus remains visible through the shared outline. On phones, links wrap in a strip, have a 3.5rem minimum height and stack icon over label. Navigation has no disabled or separate pressed variant. The language control remains a labeled native select; retain Georgian default and the persisted later selection.

### Opportunity Lists and Weekly Cards

**Character:** Scanable facts separated by rules.

The opportunity list is one `surface` container with a `line` border and `radius`; rows use 1.75rem padding and bottom rules, with 1.25rem padding on phones. There is no whole-row hover or selection effect. A title button uses ink and becomes green and underlined on hover; it retains keyboard focus. Facts use labeled definition-list cells, while match explanations and caveats use `primary` and `warning` respectively. Actions remain explicit buttons. Weekly five-card items use a separate `.card` with 1.5rem padding, the same surface/line/radius family and real decision controls.

### Badges

**Character:** Small factual state labels.

Badges use 0.875rem type, 0.25rem 0.5rem padding, a 0.35rem inline gap and the `badge` radius. Neutral badges use `soft`/`ink`; selected badges use `selected`/`primary`. These are noninteractive labels without hover, focus or pressed behavior. Use them for real metadata or a saved choice, without decorative proliferation.

### Saved-Profile Summary

**Character:** The selected direction's signature connection between saved conditions and finding now.

Inside the search work area, a wrapping status line pairs an icon and 600-weight `primary` text with an explicit edit-profile ghost button. A `line` rule and 1rem lower padding keep the summary visibly attached to the search action. Saved conditions wrap as plain 0.875rem ink text rather than extra badges. The primary search action uses the current saved account state; the separate notification aside shows its own saved enablement state and management action. The summary is not a separate clickable card; only its button has control states.

### Feedback and Dialogs

**Character:** Honest state with a clear next step.

`Notice` combines a 1.25rem info/check icon and text in a soft, bordered, `radius-sm` box with 1rem padding. Errors use `danger-soft`, a `danger` edge and `role=alert`; neutral and success notices use `role=status`. Success uses `selected`, a `primary` edge and green check icon. Empty sections use a heading, explanation and recovery actions with a bottom rule. Loading uses explicit status text and a spinner, with simple static skeleton lines when needed. Error, empty and successful states stay distinct.

`Modal` uses the native dialog, an accessible title, a close button, Escape handling and focus restoration. It uses the reserved dialog elevation, `radius-lg` and 1.75rem padding, reduced to 1.25rem on phones. These feedback containers have no independent hover, pressed or disabled states; controls inside them retain their normal states.

Control-color transitions take 160ms. The loading spinner rotates over 0.8s with linear timing; reduced-motion preference disables animations and transitions. There are no decorative motion effects.

## Do's and Don'ts

### Do:

- **Do** use `primary` for the main action and explicit selected state, with native checks, text or icons carrying the same meaning.
- **Do** use Noto Sans Georgian through `--font-sans`, retain Georgian on first visit and persist the user's later language choice.
- **Do** keep the 2.875rem minimum control height and the 3px focus outline with a 3px offset.
- **Do** use the 86rem, 68rem and 48rem breakpoints to reflow real content and keep both languages readable.
- **Do** retain saved-profile context beside manual search and a separate future-notification state and action.
- **Do** keep source facts, missing information, saved state and recoverable errors explicit in the existing visual hierarchy.

### Don't:

- **Don't** add gradients, decorative badges, ornamental animation or repeated nested cards to this restrained workspace.
- **Don't** replace native radios and checkboxes with color-only selection or remove the full-label focus treatment.
- **Don't** apply the dialog shadow to ordinary search, list, form or notice surfaces.
- **Don't** shrink controls below the 2.875rem minimum or prevent Georgian labels and source titles from wrapping.
- **Don't** present a failed search as an empty success, a saved notification choice as verified delivery, or a source-link opening as a completed application.
- **Don't** introduce a second display family or use the curator's monospace role for the student interface.
