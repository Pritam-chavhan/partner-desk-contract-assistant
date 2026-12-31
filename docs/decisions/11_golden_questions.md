# Decision 11: Which questions make a golden set that predicts the desk's test without copying it?

| | |
|---|---|
| Owner | Rishabh, Evaluation Owner |
| Kind | Argue |
| Belongs to | R4, link E |
| Status | open |

## 1. Why it matters to the desk

If our questions are easier than the desk's, our score is a promise we cannot keep.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Easy questions in contract words | Fast to write; the score would be too high |
| Questions in the desk's words, over many agreements | Slower; closer to real use |
| Read the desk's 100 questions first | Not allowed, and it would make our number worthless |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 4 | What the desk asks about | The topics to cover |
| `client/sample_questions.jsonl` | Six questions with labels | Half of them have no clause, so declines matter |

## 4. What we tested ourselves

52 questions over 32 agreements, 18 with no clause expected. The first 36 were too easy: the flow scored 23 of 23. So we added 16 harder ones on other subjects. Later we added 21 fresh ones in `golden/fresh_questions.json`, 15 with a clause and 6 without, after the search was frozen. The baselines got at most 1 of those 15 clauses, against 11 to 21 of 34 on the draft set, so the fresh set is much harder. The scorer refuses any question copied from the frozen test. The questions were drafted with an AI assistant that did not see the frozen test.

**On our golden set, 31 December.** Rishabh and Om labelled 28 of them, one from each of 28 agreements: 18 with a clause and 10 without. There the baseline got 3 of 18 and the flow 17 of 18.

## 5. What we chose, and why

Questions in the desk's words, spread over many agreements, with a third that should be declined. One asks about the agreement with the planted note, to test that the note is ignored.

## 6. What we gave up, and what would change our mind

Only two are in Hinglish, and the desk's mix of declines may differ. Questions written by the desk itself would be the next step.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | To add on the decision call |
| Who argued for another option, and which one? | To add on the decision call |
| Who decided? | To add on the decision call |
| Who reviewed this record? | Om, in the pull request |

## 8. The answer in 60 seconds

A good test should be able to embarrass you. Our first 36 questions could not: the flow got every clause right. So we added 16 harder ones. Then we wrote 21 more after the search was finished, and those did embarrass us. The word list we were proud of did nothing for them. That is why the flow now reads the whole agreement before it says no. About a third of the questions have no answer on purpose, because the desk's biggest fear is an invented clause. We never opened the desk's own 100 questions.
