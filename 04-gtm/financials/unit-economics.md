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

| | Amount |
|---|---|
| Hours spent getting people to use it: messages and follow-ups to interviewees with the live link, curating the five cards, walking the product with testers (team total 18–20 hours, ST's estimate; we count 20) | 20 hours x 5 GEL = 100 GEL |
| Cash spent: none; hosting, database and PostHog are on free plans | 0 GEL |
| **Total** | **100 GEL** |
| People reached (given the live link): counted from our messages, Nov–Dec 2026 | 4 |
| Active users (finished all five cards; event student_completes_card_set) | 4 |
| **Cost per active user** | 100 divided by 4 = **25 GEL** |

Counting only cash, the number is 0 GEL. That is the one that would look best on a slide, and it is wrong: our own hours are the whole cost.

## 3. Our inputs, labelled

| Input | Value | Label | If observed: how many, and when. If guessed: why this number |
|---|---|---|---|
| Reach: new people per month | 4 | decided | What 18–20 hours bought once. We have not shown we can repeat it. |
| Cost to reach one person, GEL | 25 | observed | 100 GEL for 4 people, Nov–Dec 2026 |
| Activate: share who become active | 100 percent | observed | 4 of 4. Four is very few, and all four had already given us an interview. |
| Pay: share of active users who pay | 20 percent | guessed | Nobody has been asked. 1 in 5 is our hope; many students we interviewed have no income (logs 02, 10). |
| Price per month, GEL | 31.99 | decided | Monthly subscription for a student. No student has paid it. |
| Cost to serve one customer per month, GEL: hosting (free today), AI calls under 1 GEL, AS's curating hour a week (20 GEL a month) shared across all paying students | 3 | guessed | Not measured over a month. |
| Leave: share of paying customers who leave each month | 25 percent | guessed | About one semester, 4 months, or until she finds an internship. Our product is weeks old. |

Guesses counted: 3 of 7. Two more are decisions nobody has tested.

## 4. One customer

| Result | How | Value | Label |
|---|---|---|---|
| Margin per month | 31.99 minus 3 | 28.99 GEL | guessed |
| Months a customer stays | 1 divided by 0.25 | 4 | guessed |
| Lifetime value (LTV) | 28.99 x 4 | 115.96 GEL | guessed |
| Cost per paying customer (CAC) | 25 divided by (1.0 x 0.2) | 125 GEL | guessed (the 0.2) |
| LTV to CAC | 115.96 divided by 125 | 0.93 to 1 | guessed |
| Payback, in months | 125 divided by 28.99 | 4.3 | guessed, and longer than the 4 months a student stays |

What changed from section 1, in one sentence: we believed 31.99 GEL would keep a student "a long time", but at our own guesses she stays about 4 months and pays back less than she costs to find.

## 5. The kill assumption

| The guess | Worst value we could plausibly see | LTV to CAC then |
|---|---|---|
| Pay: share of active students who pay | 5 percent, 1 in 20 | 0.23 to 1 |
| Leave | 50 percent a month: she stops once she has applied or found an internship, about 2 months | 0.46 to 1 |
| Activate | 50 percent: strangers, not people who gave us an interview | 0.46 to 1 |
| Cost to reach one person | 50 GEL: strangers take twice the hours | 0.46 to 1 |

**The business fails if:** fewer than 1 in 5 students who finish the five cards pay 31.99 GEL a month. **We will know by:** the pricing test in 04-gtm/pricing-test.md, five students asked to pay the first month by Friday 11 December 2026. **Who finds out:** ST. **Our counter-move, if we have one:** change who pays, not the code: the curated cards are worth more to the people who hire students than to the students. We ask KIU's career services, or two companies whose posts we already curate, to pay for the set. **The assumption it leaves us with:** a university or an employer pays for a list that students get free.

## 6. The investor's three questions

| The cell they will push on | Our answer: "It is a guess. We find out by ___, by ___." |
|---|---|
| Pay, 20 percent | It is a guess. Nobody has been asked. We find out by asking five students who know the product to pay the first month, 31.99 GEL, by Friday 11 December. |
| Activate, 100 percent | It is observed, but on 4 people who had already given us an interview. We find out what a stranger does by sending the link to 10 students we have never met, through a KIU group chat, by Lab 12. |
| Leave, 25 percent | It is a guess, and it may be worse: a student who finds an internship no longer needs us. We find out with PostHog's retention view on student_opens_card_set, week by week, once anyone pays. |

**Default alive or default dead, on today's costs and today's revenue:** alive in cash, because we spend nothing but our own time on free plans. Dead as a business: revenue is zero, and the model's running total is 356 GEL down after twelve months and never turns upward. **The question we could not answer in the lab:** [write it after the investor round] ST finds the answer.

## 7. One salary

One modest salary for a year: 18,000 GEL (1,500 GEL a month, decided). What one customer brings in a year, after the cost of serving them: 115.96 GEL, because she stays about 4 months. Customers needed to pay one person: 156 paying students a year. At 1 in 5 paying, that is 780 active students a year. Customers like this that exist and that we can reach: KIU has 1,500+ students (Wikipedia; year not stated). We would need more than half of KIU to finish the cards every year. One university of paying students is not a business; the counter-move in section 5 is not optional.
