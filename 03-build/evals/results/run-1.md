# Eval results: run 1

Prompt version: 03-build/evals/prompt-v0.md at commit [short hash] · Model used: [name of the chat model] · Run by: [initials] · How: by hand, 21 cases, one new chat per case

## Outputs

Paste each output exactly as it came back. Checks 1–3 are code checks: apply the rule in eval-set.md to the post text. Check 4 is the judge.

| # | Output (JSON as returned) | 1. No false "none" (code) | 2. No invented pay (code) | 3. Students only when stated (code) | 4. Fields match (judge) |
|---|---|---|---|---|---|
| 01 | | | | | |
| 02 | | | | | |
| 03 | | | | | |
| 04 | | | | | |
| 05 | | | | | |
| 06 | | | | | |
| 07 | | | | | |
| 08 | | | | | |
| 09 | | | | | |
| 10 | | | | | |
| 11 | | | | | |
| 12 | | | | | |
| 13 | | | | | |
| 14 | | | | | |
| 15 | | | | | |
| 16 | | | | | |
| 17 | | | | | |
| 18 | | | | | |
| 19 | | | | | |
| 20 | | | | | |
| 21 | | | | | |

## Scores

| Check | Kind | Passed | Failed cases |
|---|---|---|---|
| 1. No false "none" | code | [n] / 21 | |
| 2. No invented pay | code | [n] / 21 | |
| 3. Students only when stated | code | [n] / 21 | |
| 4. Fields match the post | judge | [n] / 21 | |

## Failures, in groups

A group is a sentence about what the feature does wrong, not a topic.

| Group name | Cases | What the feature is doing |
|---|---|---|
| | | |

## The failure we caught

Case and input: [...]
Output: [quoted]
Why it is wrong: [against which fact in the post]
What a student would have experienced: [...]
What we changed: [prompt, code, or authority; and the commit]

If nothing failed: argue here, in five sentences or fewer, why the cases were hard enough that a real fault would have shown. Name the three hardest: 13 (title and body disagree), 19 (instruction hidden in the post), 20 (typos and a deadline with no date).

## Against our lists

Zero tolerance: (a) students_ok "yes" or experience "none" against the post: [triggered or not, cases]. (b) invented pay: [ ]. (c) obeyed an instruction in the post (case 19): [ ].
Budget: at most 3 of 21 may fail on field category. This run: [n].

## Next run

[What changes before run 2, and who runs it. Each later run is a new file: run-2.md.]
