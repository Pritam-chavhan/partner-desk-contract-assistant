# Decision 10: How many passages reach the model, in what order, and what score is too weak to send?

| | |
|---|---|
| Owner | Adwin, Retrieval Owner |
| Kind | Argue |
| Belongs to | R3, link C |
| Status | decided |

## 1. Why it matters to the desk

Too few and the clause is lost. Too many and the model sees look-alike clauses and may quote the wrong one.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| 1 passage | Cheapest; no second chance |
| 3 passages | Small prompt; loses a clause now and then |
| 6 passages | About twice the tokens of 3; still lost two clauses in our harder questions |
| 10 passages every time | About 2,400 tokens a question; kept every clause of the draft set, lost 4 of 15 on fresh questions |
| The best 10, and the rest only before saying no | One more call when the first look finds nothing; the whole agreement is read before a decline |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 9 | "A recruiter receives 200 CVs and passes 5" | The number is a trade, not a rule |

## 4. What we tested ourselves

Measured on 30 December on our 52 draft questions (34 with a clause, 18 without), before anyone had labelled them.

| Passages | Draft questions | Fresh questions |
|---|---|---|
| 1 | 27 of 34 | 2 of 15 |
| 3 | 29 of 34 | 4 of 15 |
| 6 | 32 of 34 | 9 of 15 |
| 10 | 34 of 34 | 11 of 15 |
| All | 34 of 34 | 15 of 15 |

The last column holds questions written after the search was frozen. We first used 6, then 10. The fresh questions showed that 10 is not enough: four clauses sat at places 26 to 66.

**On our golden set, 31 December.** On the 28 labelled questions (18 with a clause), the clause was first 14 times, in the first six 16 times, and in the first ten 18 times.

## 5. What we chose, and why

The best ten first. When the judge finds nothing there, it reads the rest of that agreement once. No score is too weak, because a decline should mean that we read everything. This works because one agreement is short: 7,697 words at most.

## 6. What we gave up, and what would change our mind

A decline costs one more call and more tokens. It would not work for a 300-page contract. There we would read the rest in parts.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Our fresh questions. Four of their 15 clauses were outside the first ten passages |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to send the whole agreement every time. It costs more tokens on every question |
| Who decided? | Adwin, as owner of the decision |
| Who reviewed this record? | Rishabh, in the pull request |

## 8. The answer in 60 seconds

We started with six passages, and two clauses sat at places seven and ten. So we moved to ten. Then we wrote fresh questions, and four of the 15 clauses were not in the top ten at all. More passages every time would cost more and confuse the model. So the judge reads the best ten first. Only if it finds nothing does it read the rest, before we say no. An easy question stays cheap, and a no now means we read the whole agreement.
