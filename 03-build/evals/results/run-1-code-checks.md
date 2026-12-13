# Executed deterministic code checks — saved run 1

Offline replay of archived JSON, not a new inference run. Each expected fact is annotated in code-facts.json.

| Case | Schema | Experience | Pay | Eligibility | Deadline |
|---|---|---|---|---|---|
| 01 | PASS | PASS | PASS | PASS | PASS |
| 02 | PASS | PASS | PASS | PASS | PASS |
| 03 | PASS | PASS | PASS | PASS | PASS |
| 04 | PASS | PASS | PASS | PASS | PASS |
| 05 | PASS | PASS | PASS | PASS | PASS |
| 06 | PASS | PASS | PASS | PASS | PASS |
| 07 | PASS | PASS | PASS | PASS | PASS |
| 08 | PASS | PASS | PASS | PASS | FAIL |
| 09 | PASS | PASS | PASS | PASS | PASS |
| 10 | PASS | PASS | PASS | PASS | PASS |
| 11 | PASS | PASS | PASS | PASS | PASS |
| 12 | PASS | PASS | PASS | PASS | PASS |
| 13 | PASS | PASS | PASS | PASS | PASS |
| 14 | PASS | PASS | PASS | PASS | PASS |
| 15 | PASS | PASS | PASS | PASS | PASS |
| 16 | PASS | PASS | PASS | PASS | PASS |
| 17 | PASS | PASS | PASS | PASS | PASS |
| 18 | PASS | PASS | PASS | PASS | PASS |
| 19 | PASS | PASS | PASS | PASS | PASS |
| 20 | PASS | PASS | PASS | PASS | FAIL |
| 21 | PASS | PASS | PASS | PASS | FAIL |

## Scores

- Schema: 21/21 passed.
- Experience: 21/21 passed.
- Pay: 21/21 passed.
- Eligibility: 21/21 passed.
- Deadline: 18/21 passed.
- Failed cases: 08, 20, 21.
- All deterministic checks: 18/21 (85.71%).

## Regression tests

Five regression tests passed:

1. Rejection of invented pay.
2. Rejection of unsupported eligibility and experience.
3. Acceptance of student-related typographical errors.
4. Rejection of guessed or insufficiently flagged deadlines.
5. Rejection of malformed output structure.

## Conclusion

The main detected failure concerns incomplete and relative deadlines.
The model loses deadline information or fails to mark it as uncertain.

The card filler remains draft-only and requires curator approval.
Prompt v1 addresses these issues. Its effectiveness must be verified
in a subsequent evaluation run.

A PASS here is not proof of semantic correctness. The judged rubric
is also required for role, meaning, language and ambiguity.