# Decision 6: Keyword search, dense search or both, for agreement numbers and party names?

| | |
|---|---|
| Owner | Adwin, Retrieval Owner |
| Kind | Measure |
| Belongs to | R3, link C |
| Status | decided |

## 1. Why it matters to the desk

The desk says "walk away" and the agreement says "terminate without cause". Plain keywords miss that.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Keywords only (BM25) | Free and exact for names and numbers; misses other wordings |
| Keywords plus a list of contract words for each topic | Free and easy to explain; the list needs care and covers only listed topics |
| Dense search, alone or joined with RRF | Compares meaning; needs a 130 MB model and an index, and a score is hard to explain |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Class mail of 19 December 2026, sections 2 and 3 | BM25, hybrid search and RRF | Keywords are strong on names; meaning needs something more |

## 4. What we tested ourselves

Measured on 30 December on our 52 draft questions (34 with a clause, 18 without), before anyone had labelled them.

| Search | Right passage first | In the first 6 | Right clause |
|---|---|---|---|
| BM25, clauses | 12 of 34 | 27 of 34 | 11 of 34 |
| BM25 plus topic words | 27 of 34 | 32 of 34 | 21 of 34 |

The first list had twelve topics. On harder questions it missed 3 of 11 clauses, so it now has 21.

Then we compared five searches on the same questions, with `python -m src.compare_search`. The dense model is bge-small-en-v1.5, running on the laptop. The number is how many clauses are in the first ten passages.

| Search | Draft questions (34) | Fresh questions (15) |
|---|---|---|
| Keywords | 30 | 11 |
| Keywords + topics | 34 | 11 |
| Dense | 22 | 10 |
| Keywords + dense | 27 | 11 |
| Keywords + topics + dense | 32 | 11 |

The fresh questions were written after the search was frozen, so they are the fair column. There, no search beats another by more than one question.

**On our golden set, 31 December.** On the 28 labelled questions (18 with a clause), the clause was in the first ten passages this often: keywords 16, keywords + topics 18, dense 11, keywords + dense 13, all three 17. Right clauses in the baseline went from 4 to 10 of 18 with the topic words.

## 5. What we chose, and why

BM25 with topic words, inside one agreement. The agreement number picks the file, so numbers and party names never depend on search. Dense search brought no gain we could measure, so we left it out. What search misses is caught later: the flow reads the rest of the agreement before it declines (decision 10).

## 6. What we gave up, and what would change our mind

The topic list and the draft questions were written together, so the gain on them is flattering. The list still saves a second look on common topics. We tried one small dense model. If agreements became too long to read in full, search would matter more, and we would test a stronger one.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | BM25 came from the class mail of 19 December. The topic words were in the first version of the code (see `ai/`) |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was keyword and dense search joined with RRF. On fresh questions it found 11 of 15, the same as keywords alone |
| Who decided? | Adwin, as owner of the decision |
| Who reviewed this record? | Rishabh, in the pull request |

## 8. The answer in 60 seconds

The desk says "walk away". The contract says "terminate without cause". So we gave keyword search the words contracts use, and on our first questions right clauses went from 11 to 21 out of 34. Then we checked ourselves. On 15 fresh questions the word list did nothing. We also tried dense search, which compares meaning, and joined the two. All of them put 10 or 11 of the 15 clauses in the top ten. So search alone does not solve this. We kept the simplest one, and we let the flow read the rest of the agreement before it says no.
