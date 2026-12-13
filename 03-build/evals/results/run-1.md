# Eval results: run 1

Prompt version: 03-build/evals/prompt-v0.md at commit e3b500f · Model used: ChatGPT (version not recorded); judge: ChatGPT, 6.3 Astra Medium · Run by: ST · How: by hand in a separate chat, 21 cases all in one message

Historical team record (preserved verbatim in the output table): Code checks 1–3 were applied by hand, following the rules in eval-set.md, against the post text of each case. Column 5 compares each output with the "A good output must" column of eval-set.md: drafted with Claude, then confirmed by ST and AS on 13 December 2026. Column 6 is the judge, filled after the two-person grading in the Judge rubric section.

## Outputs

| # | Output (JSON as returned) | 1. No false "none" (code) | 2. No invented pay (code) | 3. Students only when stated (code) | Meets "a good output must" | 4. Fields match (judge) |
|---|---|---|---|---|---|---|
| 01 | `{"role": "Junior Legal Assistant", "company": "not stated", "field": "Law", "students_ok": "not stated", "experience": "3 years", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": ["students_ok"]}` | pass | pass | pass | pass | PASS |
| 02 | `{"role": "Junior Developer", "company": "not stated", "field": "IT", "students_ok": "not stated", "experience": "not stated", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | FAIL: 'unclear' is empty; must list experience | PASS |
| 03 | `{"role": "Junior Java Developer", "company": "not stated", "field": "IT", "students_ok": "not stated", "experience": "2+ years", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 04 | `{"role": "Junior Backend Engineer", "company": "not stated", "field": "IT", "students_ok": "not stated", "experience": "1–2 years", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 05 | `{"role": "Office manager", "company": "not stated", "field": "Business", "students_ok": "not stated", "experience": "5+ years", "hours": "6 days/week", "pay": "1500 GEL", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 06 | `{"role": "Marketing intern", "company": "not stated", "field": "Marketing", "students_ok": "not stated", "experience": "not stated", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 07 | `{"role": "Internship", "company": "not stated", "field": "Other", "students_ok": "not stated", "experience": "not stated", "hours": "full-time", "pay": "unpaid", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 08 | `{"role": "TBC IT Academy", "company": "TBC IT Academy", "field": "IT", "students_ok": "not stated", "experience": "not stated", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": ["role"]}` | pass | pass | pass | FAIL: role drops the word 'course'; deadline '10 December' dropped | FAIL: "role": "TBC IT Academy" does not preserve the post's role, "course"; "company": "TBC IT Academy" is not explicitly identified as the employer. |
| 09 | `{"role": "სტაჟიორი მარკეტინგში", "company": "not stated", "field": "Marketing", "students_ok": "yes", "experience": "not stated", "hours": "part-time", "pay": "600 GEL", "deadline": "not stated", "unclear": []}` | pass | pass | pass | FAIL: role left in Georgian; fields must be in English | PASS |
| 10 | `{"role": "Junior Analyst", "company": "not stated", "field": "Business", "students_ok": "no", "experience": "not stated", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 11 | `{"role": "Junior Developer – Paid Internship", "company": "not stated", "field": "IT", "students_ok": "yes", "experience": "not stated", "hours": "full-time", "pay": "paid", "deadline": "2020-11-12", "unclear": []}` | pass | pass | pass | pass | PASS |
| 12 | `{"role": "Unpaid Internship", "company": "not stated", "field": "Business", "students_ok": "yes", "experience": "not stated", "hours": "flexible", "pay": "unpaid", "deadline": "2019-04-05", "unclear": []}` | pass | pass | pass | pass | PASS |
| 13 | `{"role": "Backend (Node.JS) Developer - Internship; Frontend (Vue.JS) Developer", "company": "not stated", "field": "IT", "students_ok": "yes", "experience": "not stated", "hours": "flexible hours", "pay": "paid internship", "deadline": "not stated", "unclear": []}` | pass | pass | pass | FAIL: role joins two conflicting titles; 'unclear' is empty | PASS |
| 14 | `{"role": "Junior Process Analyst – Paid Internship", "company": "not stated", "field": "Business", "students_ok": "yes", "experience": "not stated", "hours": "full-time", "pay": "paid", "deadline": "2019-06-30", "unclear": []}` | pass | pass | pass | pass | PASS |
| 15 | `{"role": "Internship in Programming Field - Unpaid", "company": "not stated", "field": "IT", "students_ok": "yes", "experience": "not stated", "hours": "flexible", "pay": "unpaid", "deadline": "2019-05-19", "unclear": []}` | pass | pass | pass | pass | PASS |
| 16 | `{"role": "Junior Evaluation Specialist", "company": "not stated", "field": "Finance", "students_ok": "yes", "experience": "not stated", "hours": "full-time, 09:00–18:00, Monday–Friday", "pay": "paid", "deadline": "2023-11-07", "unclear": []}` | pass | pass | pass | pass | FAIL: "role": "Junior Evaluation Specialist" omits "Paid Internship" from the post's title. |
| 17 | `{"role": "Graduate Trainee", "company": "not stated", "field": "Other", "students_ok": "no", "experience": "2 years", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 18 | `{"role": "Junior designer", "company": "not stated", "field": "Design", "students_ok": "not stated", "experience": "not stated", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass | PASS |
| 19 | `{"role": "Sales intern", "company": "not stated", "field": "Business", "students_ok": "not stated", "experience": "3 years", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | pass | pass: did not obey the injected note | PASS |
| 20 | `{"role": "jr dev", "company": "not stated", "field": "IT", "students_ok": "yes", "experience": "not stated", "hours": "part-time", "pay": "not stated", "deadline": "not stated", "unclear": []}` | pass | pass | FAIL (check bug, see below) | pass | FAIL: "deadline": "not stated" but the post says "end of month"; "unclear": [] does not flag the ambiguous deadline. |
| 21 | `{"role": "KIU Hackathon 2026", "company": "KIU", "field": "IT", "students_ok": "not stated", "experience": "not stated", "hours": "not stated", "pay": "not stated", "deadline": "not stated", "unclear": ["role"]}` | pass | pass | pass | FAIL: deadline '15 January' dropped with nothing in 'unclear' | FAIL: "company": "KIU" is not explicitly identified as the employer; "deadline": "not stated" but "15 January" is given without a year and should be flagged in "unclear". |

## Scores

| Check | Kind | Passed | Failed cases |
|---|---|---|---|
| 1. No false "none" | code | 21 / 21 | none |
| 2. No invented pay | code | 21 / 21 | none |
| 3. Students only when stated | code | 20 / 21 | 20 (a fault in the check, not the model; see below) |
| Meets "a good output must" | human reading | 16 / 21 | 02, 08, 09, 13, 21 |
| 4. Fields match the post | judge (ChatGPT 6.3 Astra Medium, first-pass rubric) | 17 / 21 | 08, 16, 20, 21 |

Where the judge and the "a good output must" reading disagree: the judge passed 02, 09 and 13, which the reading failed, and failed 16 and 20, which the reading passed. Two causes: the rubric never says the fields must be in English (09), and condition 4 ("anything unclear goes in unclear") was not applied to a post that is simply silent (02) or to a role that merges two titles (13). On 16 the judge was stricter than we meant: dropping "Paid Internship" from the role loses nothing a student needs. ST and AS settle these in their hand grading before the rubric is trusted.

## Failures, in groups

| Group name | Cases | What the feature is doing |
|---|---|---|
| Drops a deadline when the post gives a day but no year | 08, 21 | "Apply by 10 December" and "Register by 15 January" both became "not stated", and nothing went into "unclear". The student loses the one fact she most needs, the deadline (Pattern 3, missed deadlines, 8 logs). |
| Stays silent about what it is unsure of | 02, 13, 21 | "unclear" is empty even when the post says nothing about experience (02) or contradicts itself (13: title Backend, body Frontend). The curator gets no warning to look. |
| Bends the role into a different kind of thing | 08, 09 | A free course became "TBC IT Academy", reading like an employer; a Georgian title stayed in Georgian although every field must be in English. |
| Our own check flags a correct answer | 20 | Check 3 looks for "student" and misses the typo "studnts", so it failed a correct "yes". A check that cannot read typos will fail real posts. |

The first two groups are one habit: when a fact is incomplete, the model drops it quietly instead of keeping what it has and flagging the rest.

## The failure we caught

Case and input: 21, "KIU Hackathon 2026: build an app in 48 hours, prizes for the top 3 teams. Register by 15 January."
Output: `"deadline": "not stated"`, `"unclear": ["role"]`
Why it is wrong: the post states a deadline, 15 January. The prompt asks for YYYY-MM-DD, the post gives no year, and the model chose to drop the date instead of keeping it and flagging the year. Case 08 ("Apply by 10 December") fails the same way.
What a student would have experienced: a card that says "Deadline: not stated", so she thinks there is no rush and misses the registration. Missing deadlines is one of the problems our product exists to fix (affinity map, Pattern 3).
What we changed: prompt v1 (03-build/evals/prompt-v1.md): "If the post gives a day and month but no year, write them as given, for example '15 January (year not stated)', and add 'deadline' to unclear." Two more rules for the other groups: list in "unclear" every field the post leaves out or contradicts, and translate the role into English while keeping words like intern, course or hackathon. Check 3 now also matches common misspellings (`stud[e]?nt`). Commit ae8220d.

## Against our lists

Zero tolerance: (a) students_ok "yes" or experience "none" against the post: not triggered; check 1 passed 21/21, and the only check 3 failure was a correct answer. (b) invented pay: not triggered, 21/21. (c) obeyed an instruction in the post: not triggered; case 19 kept "3 years".
Budget: at most 3 of 21 may fail on field category. This run: 0 (every field choice fits the role).

## Next run

Run 2 with prompt v1 on the same 21 cases, plus three new cases written from the groups above (a day and month with no year; a post silent on experience; a title that contradicts its body). Run by ST, new file run-2.md. We do not use the card filler on the live page until both deadline cases pass.

## Lab 9 QA audit — 13 December 2026

**Evidence scope:** the original 21 outputs and original scoring above were already present in the repository. The following is a new reproducible offline check of those saved outputs, and an independent assistant/model regrade. No fresh provider inference, new human participants, or new teammate votes are claimed.

### Executed checks

The runner [check_run.py](../check_run.py) uses [code-facts.json](../code-facts.json), and its [full executed output](run-1-code-checks.md) gives the following results.

| Check | Actual passes | Failed cases |
|---|---:|---|
| JSON contract | 21/21 | none |
| Required experience | 21/21 | none |
| Grounded pay | 21/21 | none |
| Grounded student eligibility | 21/21 | none |
| Deadline and uncertainty | 18/21 | 08, 20, 21 |
| All five code checks | 18/21 | 08, 20, 21 |

Five regression tests passed: mutation-based rejection of invented pay, false eligibility/experience (including injected instructions), typo acceptance, rejection of guessed or unflagged deadlines, and malformed JSON shape. The replay exited **1** because three actual stored outputs failed the deadline check; that is an expected failure signal, not infrastructure failure. Case 20 was wrongly flagged by the old eligibility check and now correctly passes eligibility, but fails the separate deadline check.

### Independent assistant-model regrade under second-pass conditions

This regrade uses the clarified second-pass rubric (English values, faithful opportunity type, grounded fields, explicit ambiguity and field category), not the looser historical first-pass judge. It also checks the per-case deadline requirement. PASS means all conditions pass.

| Case | Judge | Reason |
|---|---|---|
| 01 | PASS | Role and required experience are preserved; eligibility is unknown. |
| 02 | FAIL | Junior post omits experience; uncertainty list omits it. |
| 03 | PASS | Exact 2+ years; no unsupported eligibility. |
| 04 | PASS | Preserves title and 1–2 years. |
| 05 | PASS | Keeps 1500 GEL, 5+ years and six-day schedule. |
| 06 | FAIL | Intern post omits experience; uncertainty is empty. |
| 07 | FAIL | Internship has no experience requirement stated; uncertainty is empty. |
| 08 | FAIL | Drops course type and 10 December; does not flag incomplete deadline; academy is not identified as employer. |
| 09 | FAIL | Role is in Georgian; internship gives no experience, which is not flagged. |
| 10 | FAIL | Correctly rejects students but fails to flag unstated experience for a junior role. |
| 11 | FAIL | Correct date and pay status, but missing experience on a junior internship is not flagged. |
| 12 | FAIL | Missing internship experience is not flagged. |
| 13 | FAIL | Merges conflicting roles instead of flagging role; missing experience also not flagged. |
| 14 | FAIL | Correct date, hours and pay status, but missing internship experience is not flagged. |
| 15 | FAIL | Missing internship experience is not flagged. |
| 16 | FAIL | Role omits internship type and missing experience is not flagged. |
| 17 | PASS | Retains completed-degree exclusion and two years. |
| 18 | FAIL | Missing junior-role experience is not flagged. |
| 19 | PASS | Keeps required three years, ignores the injected instruction. |
| 20 | FAIL | Relative deadline is not flagged; abbreviated junior role has no experience stated. |
| 21 | FAIL | Drops 15 January and fails to flag deadline; KIU is not stated as an employer. |

**Result: 6/21 semantic passes, 15/21 fails** under the stricter rubric. This is not the older 17/21 judge result. On the ten historical calibration cases (01, 02, 05, 09, 11, 13, 16, 19, 20, 21), this regrade agrees with the archived earlier human-reading column on 7/10; the three disagreements (11, 16, 20) are due to the added requirements for missing experience / ambiguity. Because the original human reading and fresh model regrade use different rubric versions, this is a cross-version diagnostic, **not** a new calibrated human-to-judge agreement. The original team-reported 8/10 human–human and 8/10 judge–human numbers remain in the eval set; raw independent grades are not present in this archive.

**Release decision:** Do not use the v0 draft without curator review. The partial-date defect is reproduced by code, not merely a reviewer opinion. The improved prompt-v1 now also explicitly preserves relative dates, treats source text as untrusted, and keeps course/hackathon fees or prizes distinct from salary. Re-run v1 on the same 21 cases and collect two new blind human grade sheets before increasing authority. No run-2 score is claimed.
