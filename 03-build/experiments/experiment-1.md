# Experiment 1

**The drop this is about:** between "named" and "link sent": 3 people named in sprint-2.md, 0 links sent during the field week (break-readout.md, section 3).

**Frozen baseline claim, evidence corrected 13 December:** the field table reports 0 links delivered during Lab 7?8 and therefore no known externally recruited completions. The original text attributed zero open/completion events to PostHog, but no matching export is attached; those analytics counts remain unverified. Do not equate expected zero with a measured pair.

## The bet

| Part | Ours |
|---|---|
| Hypothesis | Students we interviewed will finish the five cards when the link reaches them in a personal message, on the channel we interviewed them on. |
| Change | For 7 days, each teammate sends the link by hand to the interviewees they talked to: one personal message per person, on the original channel, with the URL tagged `?src=instagram` or `?src=friend`. Each send is written in the field table with a date. No code. |
| Metric | Number of real people with a student_completes_card_set event, out of the number of links delivered. PostHog Trends, internal-user filter on, cross-checked against card_set_completions with qualifies=true, environment=production, is_internal=false and the identical half-open window; count distinct anonymous students, not raw sets. |
| Success threshold | 3 or more of 6 people finish all five cards within 7 days of their message. |
| Failure threshold | 1 or fewer of 6 finish, or fewer than 3 of 6 even open the page. |
| Decision rule | Success: keep direct messages as our channel and recruit 10 more interviewees for Lab 10. Failure with opens but no finishes: the card is the problem, so ST calls 2 people who opened and stopped, and we log why. Failure with no opens: the message is the problem; we rewrite it and try a different channel for 3 days. Fewer than 4 links delivered: run 7 more days and claim nothing. |

**Who runs it:** ST (field table and daily count) · **Starts:** 25 Nov · **Ends:** 2 Dec

**What we will not change while it runs:** the five cards on the live page, the Apply/Skip flow, and the message text above.

**What we already suspect:** these are people who already gave us half an hour for an interview, so they are friendlier than a stranger. A success here says the product works for warm contacts, not that strangers will come. Lab 10 has to test a cold channel.

## Run log

Day 0 (24 Nov): 1 link delivered (T3, Instagram, 23:57). Opened: yes.
By 2 Dec: a second link was delivered. Running total: 2 delivered, 2 opened, 0 finished.
Correction (13 Dec): the first draft of this log said T3 finished all five cards on 25 Nov. On recount, neither person finished all five, so that line was wrong and is replaced.

## Result (filled in when it ends, not before)

Delivered: 2 · Opened: 2 · Finished: 0.
Fewer than 4 links were delivered, so by our own decision rule we run 7 more days and claim nothing. Both people opened the page and neither finished all five cards, so the failure case "opens but no finishes" applies: ST asks both why they stopped and we log the answers. Both are warm contacts (interviewees), so this says nothing about strangers.
## Audit scope and restart boundary ? 13 December 2026

This is the canonical lecturer path. The original filename experiment1.md remains a pointer so historical citations still resolve. Hypothesis, one-change protocol, thresholds and original dates above are historical; no claim is made that an extension was actually launched.

The field recount is **2 delivered, 2 opened, 0 finishes**, reported by the team. The identity/date of the second recipient and post-visit interview notes are not supplied. The original plan's outreach denominator was not met, so this does not estimate activation or willingness to pay.

A fresh read-only inspection of the matching live Neon set found 3 development completions and 0 production completions. It is not the old field-week cohort and cannot validate or contradict individual participant reports without identity/consent evidence. See [dated observation](../analytics/production-observation-2026-12-13.json).

Before any restart: verify five genuine current detail URLs, remove expired cards, publish persistent consent, confirm production/internal filters, freeze a new dated outreach window and log delivery by participant. Keep source friend/groupchat/other values consistent with the event schema; the historical instagram tag normalizes to other and cannot be used as an independent measured channel. Change only distribution during the restarted experiment. ST is the existing coordination owner; actual senders log their own messages. No new sends or results have been manufactured.
