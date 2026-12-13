# Pattern Journal · ANANKE231

## Week 1 · Act like an owner, not a role

In our team contract my primary accountability is Build (fullstack development and deployment). I signed it on September 28 and named a real first outreach target, Lado Sitchinava, which is a discovery task, not a build task. The contract's one pre-written rule says no member may answer a question about the product with "that is not my role." I took that literally: discovery was my job too, and in Week 3 I acted on it by running two interviews.

Evidence: [Team contract](../../00-foundation/team-contract.md)

## Week 2 · Evidence over opinion

I added three entries to our problem pool, covering two problems. Two entries were about parking in the city center (my friends Giorgi and Nika each circled the same three streets for 20 minutes and arrived 15 minutes late). The third was about a KIU student who kept deadlines in different chats and notes, missed an assignment date, and lost 10 points. Each entry names a real person, what I saw, and a cost I could name, not an app idea. The team then chose to investigate Saba's job-search problem.

Evidence:
- [Problem pool](../../00-foundation/problem-pool.md)
- [DECISIONS.md](../../DECISIONS.md) (Wk2 line)

## Week 3 · Kill your favorite idea

My contract accountability is Build, but I personally asked the questions in two discovery interviews, 07 and 08, and wrote both logs. In interview 07, a third-year Computer Science student contacted employers because posts said "junior level" and was told experience was needed. In interview 08, a second-year Business Administration student described duplicate posts, missing salary and hours, and job alerts irrelevant enough to turn off. Our prediction said we were wrong if students did not raise too few jobs or unfair pay on their own. Neither of my two students raised either, and DECISIONS.md records that prediction as killed with both logs listed as evidence. Both logs are committed in the team repo, and what these students actually said is part of why we dropped our first explanation.

Evidence:
- [Interview 07 — Computer Science student](../../01-discovery/interview-logs/07-student-cs.md)
- [Interview 08 — Business Administration student](../../01-discovery/interview-logs/08-student-business.md)
- [DECISIONS.md](../../DECISIONS.md) (Wk3 line)

## Week 4 · The prototype is the conversation

My logs 07 and 08 are cited in our patterns analysis (07 in Patterns 1 to 3, 08 in Patterns 1 to 4), including Pattern 1, the strongest pattern, which our Wk4 problem statement in DECISIONS.md restates. Both logs point to the same gap: students cannot tell from a post whether they qualify, and duplicate posts and irrelevant alerts add noise. That feeds our prototype plan's riskiest assumption: that a student who sees a post's key facts (requirements, hours, salary, deadline) on one card can decide to apply or skip without opening the original post. The test can fail: a tester fails if they open or request the original post for 2 or more of the five cards, say they would still check the original for 2 or more cards, or take over 5 minutes. The assumption is rejected if 3 or more of 5 testers fail. My logs also suggest two follow-up questions: request the original "junior" post and an example of a duplicated listing. These are proposed follow-ups, not an additional DECISIONS.md entry.

The prototype is planned, not yet built or tested. The Lab 4 schedule calls for building it in Lab 5; I will document the results once testing happens.

Evidence:
- [Interview 07 — Computer Science student](../../01-discovery/interview-logs/07-student-cs.md)
- [Interview 08 — Business Administration student](../../01-discovery/interview-logs/08-student-business.md)
- [Patterns analysis](../../01-discovery/synthesis/patterns-analysis.md)
- [DECISIONS.md](../../DECISIONS.md) (Wk4 problem-statement line)
- [Prototype plan](../../02-design/prototype-plan.md)

## Weeks 5 to 7 - existing HW2 record

Consolidated on 13 December 2026 from Ani's already committed [HW2](hw2.md), verbatim below. This is not a new assistant-authored personal experience, same-week journal or independent verification of the attributed production walk.

These entries were reconstructed from project commits, documentation and my local testing.

### Week 5 · One metric that matters

During Week 5, I contributed to our clickable CareerCards prototype using HTML, CSS and JavaScript. Building a quick prototype let us explore the student journey without waiting for the backend. I learned that counting page visits does not tell us whether students actually benefit from our product. A better metric is how many students finish all five Apply/Skip decisions within five minutes.

### Week 6 · The smallest complete journey

During Week 6, my assigned frontend responsibilities included displaying five opportunities, showing their important details and supporting Apply/Skip interactions. I also contributed to planning and documentation beyond my assigned development work. I learned that an MVP must provide a complete experience, not just attractive screens. The student should finish the journey with a useful list of opportunities.

### Week 7 · Ship to learn

During Week 7, I ran the Next.js frontend and FastAPI backend locally to test their integration. Both applications started, but the opportunities could not load because my local database connection or required migrations were unavailable. Saba's report confirms that he subsequently walked the five-card journey on the Railway production website, which showed that the deployed version could complete the main interaction. However, I learned that working frontend functionality and verified analytics are different things. Our team still needs evidence that browser events reach PostHog from the version actually served in production.

