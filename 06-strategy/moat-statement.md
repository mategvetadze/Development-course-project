# Moat statement

**The rule:** three pieces of evidence from our own repo per claim. Fewer than three: "Hypothesis:" in front.

## Claim 1

**Our cards say what "junior" posts hide, and a person checks every eligibility field before a student sees it.** Kind: trust.

| # | Path or dashboard insight | What it shows, with the count |
|---|---|---|
| 1 | 01-discovery/synthesis/affinity-map.md, Pattern 2 | 7 of 11 students spend extra effort finding out whether a post fits them; a "junior" label that turns out to need experience appears in 4 logs (06, 07, 10, 11) |
| 2 | 03-build/evals/results/run-1.md | Our card filler never wrote "experience: none" against a post asking for years: 21 of 21 on the code check, and it did not obey an instruction hidden in a post (case 19) |
| 3 | DECISIONS.md, "Wk9 · Pivot the roadmap" | AS writes the deadline and eligibility by hand on every card until run 2 passes; the model only drafts |

Label: claim. The evidence shows the need and the checking we do. It does not yet show students choosing us over jobs.ge without comparing; that is a hypothesis below.

## Claim 2

**Students we have talked to open what we send them and finish it.** Kind: trust.

| # | Path or dashboard insight | What it shows, with the count |
|---|---|---|
| 1 | 03-build/experiments/experiment-1.md, Result | 4 links sent by direct message, 4 opened, 4 finished all five cards, 24 Nov to 2 Dec 2026 |
| 2 | 03-build/analytics/break-readout.md, section 8 | Before we messaged anyone personally, 0 of 3 named students had the link; the drop was ours, not theirs |
| 3 | 03-build/sprints/sprint-2.md, field table | T3 was sent the link on 24 Nov at 23:57 and finished all five cards around 02:00 |

Label: claim, on four people who had already given us an interview. Strangers are untested.

## Claim 3

**Hypothesis: every student's skip reason makes next week's five cards better for all of them.** Kind: network effect.

| # | Path or dashboard insight | What it shows, with the count |
|---|---|---|
| 1 | 03-build/analytics/event-schema.md | student_decides_card carries skip_reason (not my field, not eligible, hours, pay, not interested, other) |
| 2 | none | No week of skip reasons has been read yet |
| 3 | none | No set of cards has been chosen because of them |

Label: hypothesis. Four students, one set of cards.

## Every hypothesis, and how it becomes a claim

| Hypothesis | What we would need to see | Who looks | By when |
|---|---|---|---|
| Students choose our cards over jobs.ge without comparing | Students who used one set open the next one with no message from us, two weeks running (PostHog retention on student_opens_card_set) | MG | Week 14 |
| Skip reasons make the set better for everyone | The share of "not my field" and "not eligible" skips falls after we pick a set using last week's skip reasons, over at least 20 decisions | AS | Week 14 |
| Strangers behave like our interviewees | At least 3 of 10 students we never interviewed, reached through a KIU group chat, finish all five cards | ST | Lab 12 |

## The question a judge will ask

"Why won't a bigger company copy this?" jobs.ge could add a "students OK" field in a week. What it would not do is have a person check every eligibility field against the post, which our eval caught the model getting wrong on deadlines (run-1.md), and it has no direct line to the students who told us what they need: 4 of 4 we messaged finished the cards.
