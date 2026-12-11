# SLO sheet

| | |
|---|---|
| **The promise, in our user's words** | "Deciding on this week's openings takes a few minutes, not the hour my last search took." Log 08: the last search "took about an hour rather than the intended ten minutes". Log 10: "I check five places and waste a lot of time." |
| **Indicator (how we measure it)** | ms_total on the event student_completes_card_set (03-build/analytics/event-schema.md), read in a PostHog Trends insight with the internal-user filter on: count of completions with ms_total ≤ 300000, divided by all completions |
| **Target and window** | 90 percent of real completions within 5 minutes (300,000 ms), over any 28 days |
| **Error budget** | 1 in 10 completions may take longer than 5 minutes in a 28-day window |
| **What we do when the budget is spent** | The next sprint shortens the card (fewer fields, or a clearer order) before any new story. MG decides, because MG owns the student page. |
| **Today, with honest numbers** | 4 real completions, 24 Nov to 2 Dec 2026 (03-build/experiments/experiment-1.md). Their ms_total values have not yet been read from PostHog; MG reads them before Lab 11. Four measurements are far too few to claim 90 percent of anything. The method is set; the claim waits for volume. |
| **Known risk** | ms_total is sent by the browser. If the live student page served from backend/ does not send it, the property is empty and this SLO cannot be read: MG checks that the four completion events carry a number. Also: a student who leaves the tab open and comes back later counts as slow, though the card was not the problem. |
