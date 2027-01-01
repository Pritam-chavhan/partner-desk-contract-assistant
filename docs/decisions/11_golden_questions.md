# Decision 11: Which questions make a golden set that predicts the desk's test without copying it?

| | |
|---|---|
| Owner | Rishabh, Evaluation Owner |
| Kind | Argue |
| Belongs to | R4, link E |
| Status | decided |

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

**On the desk's sealed test, 1 January.** The flow gave a false clause in 9 of 40, against 0 of 24 on our own questions. Later that day, 50 questions in the style of the desk’s samples showed the same kind of mistake, 5 times in 36 (decision 12).

## 5. What we chose, and why

Questions in the desk's words, spread over many agreements, with a third that should be declined. One asks about the agreement with the planted note, to test that the note is ignored.

## 6. What we gave up, and what would change our mind

Only two are in Hinglish, and the desk's mix of declines may differ. The sealed test showed the larger gap: we wrote short, direct questions, and the desk asks broad ones that sound as if a clause exists. Next we would have two members label questions in the desk’s style.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The brief and the six sample questions: desk words, and a good share with no clause |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to keep our first 36 questions. The flow scored 23 of 23 on them, so they could not show a weakness |
| Who decided? | Rishabh, as owner of the decision |
| Who reviewed this record? | Om in the first pull request, Pritam in the last one |

## 8. The answer in 60 seconds

A good test should be able to embarrass us and expose weak spots. Our first 36 questions could not: the flow got every clause right. So we added 16 harder ones, and then wrote 21 more fresh questions after the search was finished—and those did embarrass us. The word list we were proud of did nothing for them, which is why the flow now reads the whole agreement before saying no. About a third of the questions have no answer on purpose, because the desk's biggest fear is an invented clause. We never opened the desk's own 100 questions, yet they still taught us something: a test must also sound like the people who will ask. Ours did not, and that is where we were caught.
