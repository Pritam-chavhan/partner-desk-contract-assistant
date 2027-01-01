# Decision 7: How large must a change be before you keep it?

| | |
|---|---|
| Owner | Rishabh, Evaluation Owner |
| Kind | Measure |
| Belongs to | R5, link E |
| Status | decided |

## 1. Why it matters to the desk

The last vendor reported 94 percent and nobody could check it. We must not claim a gain that is only luck.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Keep any gain | We would keep noise |
| Keep a gain larger than one standard error | Simple; the scorer prints it |
| Keep a gain larger than two | Safer; on 34 questions it hides real gains of up to about 16 points |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 12 | How wide one standard error is | On 24 questions, 60 percent is plus or minus 10 points |
| Class of 22 December 2026, statistical evaluation | Standard error and sample size | A few questions can move a score by chance |

## 4. What we tested ourselves

Measured on 30 December on our 52 draft questions (34 with a clause, 18 without), before anyone had labelled them.

| Change | Right clause | False clause | Larger than the noise? |
|---|---|---|---|
| Baseline `thin` | 11 of 34 (32% ± 8) | 18 of 18 | |
| Clause passages | 11 of 34 | 18 of 18 | No move |
| Topic words | 21 of 34 (62% ± 8) | 18 of 18 | Yes, 29 points |
| Gate that declines | 21 of 34 | 4 of 18 (22% ± 10) | Yes |
| The flow, with a language model | 33 of 34 (97% ± 3) | 0 of 18 | Yes, 35 points |
| Read the rest before declining | 33 of 34 | 0 of 18 | No move here |

The last change was made for the 15 fresh questions. Four of their clauses were outside the first ten passages, and the flow now answers all four.

**On our golden set, 31 December.** On the 28 labelled questions (18 with a clause, 10 without):

| Change | Right clause | False clause | Larger than the noise? |
|---|---|---|---|
| Baseline `thin` | 3 of 18 (17% ± 9) | 10 of 10 | |
| Clause passages | 4 of 18 (22% ± 10) | 10 of 10 | No |
| Topic words | 10 of 18 (56% ± 12) | 10 of 10 | Yes, 33 points |
| Gate that declines | 10 of 18 | 3 of 10 (30% ± 14) | Yes, 70 points |
| The flow | 17 of 18 (94% ± 5) | 0 of 10 | Yes, 39 points |

## 5. What we chose, and why

Keep a change when it moves a term by more than one standard error, or when it costs nothing and helps a step we measure on its own. Clause passages stay for the second reason.

## 6. What we gave up, and what would change our mind

We may keep a small lucky gain now and then. With 100 questions of our own we would ask for two standard errors.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The class of 22 December and the scorer, which prints one standard error beside each rate |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was two standard errors. On a set of our size it would hide real gains |
| Who decided? | Rishabh, as owner of the decision |
| Who reviewed this record? | Om in the first pull request, Pritam in the last one |

## 8. The answer in 60 seconds

We have kept a change if it moves a score by more than one standard error. On 34 questions that is about 8 points. The topic words gave 29 points, so that is real. The clause cutting gave zero on the final score, so I do not call it an improvement there. The last vendor claimed 94 percent on 50 questions it had tuned on. We did not want to be that vendor.
