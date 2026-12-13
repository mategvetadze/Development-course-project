# Field-week readout

Our state: **B — live, nobody came.** The product was live, but no real person had the link during the field week. Our field table is our data.

## 1. Is it real?

| Source | Count of student_completes_card_set from people who are not our team | Window | How it was counted |
|---|---|---|---|
| PostHog | Not verified — no PostHog export attached | Lab 7 (17 Nov) to Lab 8 (24 Nov) | Trends insight, total count, internal-user filter on |
| Database | Not verified — no Neon query result attached | same | `select count(*) from (select anonymous_id, set_id from decisions where created_at between '2026-11-17' and '2026-11-24' group by 1, 2 having count(*) = 5) t;` minus our own test ids |

Match: not verified. Expected zero from the field outreach table; no paired measurement is attached.

Expected: 0 in both, because no link reached a real person before 24 Nov 23:57 (section 3). Any count above 0 is our own testing; ST's own production walk on 24 Nov is one of those and must be excluded.

## 2. Prediction against reality

Our prediction, pasted from sprint-2.md exactly as committed:

> By Lab 8: Target 2 student_completes_card_set events from real people (ms_total <= 300000), plus at least 3 distinct real student_opens_card_set events.
> We are wrong if: 0 of the 3 contacted non-classmate students complete five decisions.

| What we predicted | Predicted | Real |
|---|---|---|
| student_completes_card_set from real people | 2 | 0 |
| Distinct real student_opens_card_set | 3 | 0 |
| Contacted students who completed five decisions | at least 1 of 3 | 0 of 0 contacted |

Did "we are wrong if" fire? Not as written: it assumed 3 students would be contacted, and none were contacted during the week. The prediction was never tested. That is the finding.

## 3. Where people stop

Our field table as a funnel, Lab 7 to Lab 8:

| Step | Count |
|---|---|
| Named in sprint-2.md (T1, T2, T3) | 3 |
| Link sent | 0 (T3 was sent one on 24 Nov 23:57, after the window) |
| Opened | 0 |
| Finished five cards | 0 |

**Widest drop:** between "named" and "link sent": 3 named, 0 sent.

What the product did in the same week: the production URL loaded and the five-card journey finished on a phone (ST, 24 Nov: five cards, Apply or Skip on each, "Your apply list" appeared). That is an attributed internal walk, not a verified mobile-data test or proof that the product caused no drop-off. Current expired cards and incomplete source links make that causal claim unsafe.

## 4. Who is standing at the drop

**The actor: our team.**

| Person | Link sent by | What happened | What did not happen |
|---|---|---|---|
| T1, 3rd-year CS student (interview 07) | AP | Named in sprint-2.md | Link sent |
| T2, 2nd-year business student (interview 08) | AP | Named in sprint-2.md | Link sent |
| T3, management student (interview 01) | ST | Named in sprint-2.md; link sent 24 Nov 23:57 | Link sent inside the field week |

Why: sprint-2.md tied every send to "after rung 3", and rung 3 (north star event confirmed in PostHog from production) was never marked passed. The deploy reached Railway during the week, but nobody updated the gate table, so the trigger to send never fired.

## 5. What the data refuses to say

| Question | Who we ask | Asked by, and by when |
|---|---|---|
| Do real students finish five cards at all? | T3, and T1 and T2 once sent | ST and AP, by Lab 9 |
| Is the card enough to decide without opening the post? | T3, after she uses it: "Was there a card you had to open the post for? Which field was missing?" | ST, within two days of her visit (new log 12) |
| Are the five live cards real openings? | AS | ST, 25 Nov |
| Does student_views_card fire from the live page? | PostHog Activity, after T3's visit | MG, 26 Nov |

## 6. Claims

**Direction:** The team records an internal phone walk, while the field outreach log drops from 3 named to 0 links sent in the original window. This supports a distribution gap; it does not independently establish end-to-end production analytics or rule out product defects.

**Not yet:** anything about whether students decide faster with cards. We have no real-user event to support it, and we make no claim about it.

## 7. What changes

**Comes off the plan:** the rule "send links only after rung 3". A link goes out as soon as the production journey is walked on a phone.

**Goes on:** sending the link, by hand, to the people we interviewed, tracked per person with a date in the field table (Experiment 1).

Wk8 · Field-week read: state B, predicted 2 completions from real people, real 0; widest drop before the product (3 named, 0 links sent), actor: our team; links now go out as soon as a phone walk passes, Experiment 1 tests direct messages to interviewees · evidence: 03-build/analytics/break-readout.md, 03-build/sprints/sprint-2.md · owner: ST

## 8. Who is next

Our field table as a funnel: named 3 · link delivered 1 (T3, 24 Nov) · opened 1 · finished 0 (corrected against Experiment 1 recount on 13 Dec; a second link was delivered later)

| Next person | Channel, and our evidence for it | Sent by | Sent in the lab? |
|---|---|---|---|
| T3, management student (interview 01) | Instagram: the channel we interviewed her on (log 01) | ST | Yes: 24 Nov 23:57 |
| T1, 3rd-year CS student (interview 07) | Messenger, the channel AP used for her interviews | AP | Not recorded |
| T2, 2nd-year business student (interview 08) | Messenger | AP | Not recorded |
| CS-6, 1st-year CS student (interview 10) | Messenger | MG | Not recorded |
| CS-7, 4th-year CS student (interview 11) | Messenger | MG | Not recorded |
| CSM-1, CS and Math student (interview 09) | Instagram, as in log 09 | ST | Not recorded |

**The exact message we sent:** "Hi! A few weeks ago you told us about searching for internships. We made a page with 5 openings; for each one, tap Apply or Skip. It takes a few minutes. It's a student project: we count clicks and decisions, never names." followed by the production URL with `?src=instagram` or `?src=friend`.

**Target before Lab 9:** 6 links delivered, 3 people finish all five cards.

## Evidence correction and present state - 13 December 2026

The state B description above is the team's historical field-week classification. Today the **course gate remains state C: not independently closed**. HTTP reachability is confirmed, but mobile-data walk, paired PostHog/DB count and public dashboard are not. Do not move the old prediction or infer a retroactive experiment launch.

[Read-only production observation](production-observation-2026-12-13.json): live and inspected Neon set match; 15 decisions and 3 completions exist, all completions labelled development. All 19 outbox rows are acknowledged development events (publish 1, decisions 15, completions 3). No production completion is eligible for the north star; acknowledgement is not a PostHog query. Browser open/view and session-start Activity evidence is not present in that outbox. Zero production rows cannot establish a zero-zero parity claim without PostHog.

The current page has two expired deadlines and all five original links point to board indexes. Its short notice omits PostHog/timing and the longer source notice is inside a client-replaced container. These concrete findings put content/consent/measurement verification on the plan before new distribution; they do not justify invented participant interviews or conversions.

Next observation: have the independent reviewer record the mobile-data walk and a second teammate observe exact Activity names; verify updated original details and consent, then send a separately dated, precommitted cohort through the same working URL. Existing ST/AP/MG/AS responsibilities remain proposals until their actual actions are logged. Participant recruitment and new quotes have not been fabricated.
