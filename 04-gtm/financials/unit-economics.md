# Unit economics

Labels used in this file: observed (it happened and you counted it), decided (you chose it), guessed (nobody has seen it yet).

## 1. What we believed (pause 1, pasted unchanged)

> ჩვენი როგორც გუნდის აზრით 31.99 ლარი არის ყველასთვის მისაღები და გადახდადი თანხა და აასევე ცვენთვისაც მისაღები და ვფიქრობ მიმზიდველიც იმისთვის რომ მომხმარებელს აიძულოს დიდხანს დარჩენა

(In our team's view, 31.99 GEL is an amount everyone can accept and pay, acceptable for us too, and attractive enough to make a customer stay a long time.)

| | Our gut number |
|---|---|
| Cost to get one person using it | not named in pause 1 |
| What they would pay per month | 31.99 GEL |
| How many months they would stay | "a long time", no number |
| The one we were least sure of | not named in pause 1; looking back, how long a student stays |

## 2. What one active user cost us

Correction recorded 13 December 2026. The earlier 4 reached / 4 active / 100% activation claim is not supported by the field log. [Experiment 1](../../03-build/experiments/experiment-1.md) records 2 links delivered, 2 opens and 0 finishes. The [read-only Neon observation](../../03-build/analytics/production-observation-2026-12-13.json) finds 3 historical completions, all labelled development, and 0 production completions. These are different populations/windows and must not be combined.

| Quantity | Evidence status | Amount or method |
|---|---|---|
| Recruitment, follow-up, visits/calls/setup hours | Historical ST estimate; not a contemporaneous time log | 18–20 hours; use 20 only for the scenario, not an observed total |
| Labour rate | Historical modelling decision, not cash paid | 5 GEL/hour |
| Labour opportunity-cost scenario | Derived from guessed hours | 20 x 5 = 100 GEL; distinguish recruitment from product development/ongoing curation before measuring CAC |
| Cash spent | Historical team report; no receipt ledger attached | 0 GEL reported; no observed cash CAC can be certified |
| People reached in the documented experiment | Team-recorded count through 2 December | 2 working links delivered; receipt confirmations not independently archived |
| Active users for that experiment | Completed five choices, not merely opened | 0 finishes recorded; no division by zero |
| Independently verified production completion sample | Read-only SQL, 13 December, with production/non-internal filters | 0; development records are excluded |
| Observed cost per active user | Not measurable with this denominator/time log | N/A, not zero GEL and not the former claimed 25 GEL |
| Scenario cost per reached person | Unverified historical assumption retained for sensitivity | 100 / 4 assumed reached = 25 GEL, **guessed**; 4 is not an observed denominator |

To replace these assumptions, each sender logs dated outreach/follow-up minutes and any cash receipt, then reconciles the same cohort's delivered links and real activations. Historical ownership is ST for field counts, with AP/MG contributing their own time records; no teammate's hours are invented here.

## 3. Seven model inputs, labelled

The workbook and CSV are a **scenario**, not actual traction or a billing launch. All derived forecasts are guessed if any dependency is guessed. The original editable README sheet was inspected on 13 December: it still says Sakhli and models hosts, not CareerCards. It is not evidence for our business.

| Input | Value | Label | Evidence or limitation |
|---|---:|---|---|
| REACH: new people per month | 4 | decided | Historical planned cadence; no repeatable acquisition observation |
| Cost to reach one person | 25 GEL | guessed | Estimated labour scenario above; missing actual hours/cohort denominator |
| ACTIVATE | 100% | guessed | Deliberately optimistic sensitivity baseline, **not observed 4/4**; documented field result is 0 finishes out of 2 delivered |
| PAY | 20% | guessed | No confirmed transfers are attached; accepting a proposed price verbally is not payment |
| PRICE | 31.99 GEL/month | decided | Historical team asking price; no student payment or new paid flow is claimed |
| Cost to serve one paying customer/month | 3 GEL | guessed | Include model/email/hosting allocation and curator support time; free plans do not eliminate labour |
| LEAVE: paying-customer monthly churn | 25% | guessed | No paying cohort/retention observations; implies 4 expected months |

Five of seven inputs are guessed, two are decided, none is certified observed. Machine-readable, formula-preserving artifacts: [workbook](model-12-month.xlsx), [CSV export](model-12-month.csv). Import the workbook into an owner-controlled Google Sheet and replace the old Sakhli link after private-window sharing verification; this chat has no Google Sheet edit grant. All **152 original lecturer formulas are unchanged**; cached calculated values and CSV agree.

## 4. One customer

| Result | Calculation | Value | Label |
|---|---|---:|---|
| Monthly contribution margin | 31.99 - 3 | 28.99 GEL | guessed |
| Expected lifetime | 1 / 0.25 | 4 months | guessed |
| LTV | 28.99 x 4 | 115.96 GEL | guessed |
| Paying-customer CAC | 25 / (1 x 0.20) | 125 GEL | guessed |
| LTV:CAC | 115.96 / 125 | 0.92768:1 | guessed |
| Payback | 125 / 28.99 | 4.3118 months | guessed |
| Break-even PAY for LTV:CAC = 1 | 25 x 0.25 / (1 x 28.99) | 21.5592% | guessed |

Compared with the gut belief, even the optimistic 20% PAY scenario fails: payback exceeds the assumed four-month lifetime. The price itself is a decision, not proof that students will stay or pay.

The 12-month lecturer model retains cohort recurrence: new payers = reach x activate x pay; existing payers churn before new payers join; revenue/cost use end-of-month paying customers. It produces **-356.27 GEL** net including labour opportunity cost over twelve months. Fractional customers are expected values, not real people. Calendar forecasts and lifetime value are different quantities.

## 5. Kill assumption and downside sensitivity

| Guessed input changed alone | Worst plausible scenario | LTV:CAC | What evidence would resolve it |
|---|---:|---:|---|
| PAY | 5% | 0.23192:1 | Completed dated commitment/payment ask, with actual receipt confirmation |
| LEAVE | 50% monthly | 0.46384:1 | A paying cohort observed through renewals/cancellations |
| ACTIVATE | 50% | 0.46384:1 | New non-team cohort with delivered links and qualified completions |
| Cost to reach | 50 GEL | 0.46384:1 | Actual sender minutes, rate and receipt ledger |
| Cost to serve | 8 GEL/month | 0.76768:1 | Provider usage plus weekly support/curation minutes |

**The business fails if:** fewer than 21.56% of active students pay 31.99 GEL/month under the other current scenario assumptions. At 5%, the ratio is 0.23:1. The historical 20% threshold was too weak because its base case already failed.

**We will know by:** reviewing independently dated outcomes from at least three of the five named pricing asks, then closing the full five-person test and matching actual payment records; that small sample is a directional decision input, not a population conversion estimate. The original 11 December deadline has passed with incomplete outcome records, so no success is declared or backdated.

**Who finds out:** ST is the historical pricing-test owner; AS coordinates this documentation correction. These are existing responsibilities, not a new claim that either completed the test.

**Counter-move:** before cutting price, ask students who declined who benefits enough to fund the service; then test a written commitment from a university career service or employer. This introduces a new payer hypothesis, not a validated pivot. Do not contact people, collect a deposit or promise refunds on someone else's behalf without the responsible teammate conducting the ask.

## 6. Investor questions

| Assumption challenged | Answer and falsifiable next observation |
|---|---|
| Why should 20% pay? | It is guessed. T1's reported verbal acceptance and T2's refusal on 8 December are two responses, zero verified transfers. ST/AP must close the remaining asks and check receipt records before changing the label. |
| Why would everyone activate? | They have not: the documented field cohort has 0 finishes from 2 delivered links. The 100% input is an optimistic scenario; AP/MG must run a separately logged new cohort, not relabel development tests as customers. |
| Why only 25% leave each month? | It is guessed. Students may stop after finding an internship. Measure actual weekly returns and subsequent paid renewals separately; an open event is not a paid renewal. |

**Default alive/dead:** not established as a financed operating business; under the scenario it is economically negative (-356.27 GEL/year including labour), with no verified recurring revenue. Reported zero cash spending does not establish a cash runway without balances/commitments.

**Investor-round observation:** no cross-team question or encounter was recorded in the repository. It cannot be invented retrospectively. The concrete unresolved question prepared for that round is: can a university/employer fund student access more efficiently than recruiting individual paying students? ST owns the historical commercial follow-up; a real peer round and its actual question remain outstanding.

## 7. One salary and reachable market

Retain the historical salary scenario of 18,000 GEL/year (1,500/month), explicitly a decision. At 115.96 GEL contribution per customer lifetime, it takes **156 paying customer lifetimes** and, at guessed 20% PAY, **780 active users**. Acquisition cost is not yet deducted from that salary comparison; with LTV below CAC, adding customers does not create salary capacity. A cohort acquired late in the year does not yield its full lifetime contribution within that calendar year.

An independently verified reachable-market count is **not available**. The 11 interview logs are research records, not 11 paying prospects or a university market-size estimate. The former uncited 1,500+ KIU claim is withdrawn as a commercial denominator. Count the actual permitted recruiting channel/cohort before asserting that 780 actives are reachable.
