# Decision 12: When does the assistant decline? A wrong decline costs time, a false clause costs trust.

| | |
|---|---|
| Owner | Pritam, Flow and Safety Owner |
| Kind | Argue |
| Belongs to | R6, link D |
| Status | decided |

## 1. Why it matters to the desk

Counsel refused the last tool because it described a clause that did not exist.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Decline only when search finds nothing | Search always finds something close, so false clauses get through |
| Decline when the judge says no passage settles it | One more call for each question; some real clauses are lost |
| Decline whenever there is any doubt | Few false clauses, but the desk goes back to reading |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 12 | At most 6 false clauses in 40, at least 36 right in 60 | The desk accepts more wrong declines than false clauses |

## 4. What we tested ourselves

Measured on 30 December on our 52 draft questions (34 with a clause, 18 without), before anyone had labelled them.

| System | False clause | Real clause declined |
|---|---|---|
| Baseline, never declines | 18 of 18 | 0 of 34 |
| Rule: a sentence must speak about the topic | 4 of 18 | 1 of 34 |
| Flow with a judge | 0 of 18 | 1 of 34 |
| The same flow on 21 fresh questions | 0 of 6 | 1 of 15 |

It lost two real clauses. G48 asks what Dynamex pays if deliveries "keep failing"; the clause says "Monthly Performance Failures". F04 asks when the loss becomes SUNWAI's; the clause says "title and risk of loss shall pass". Both clauses were in front of the judge, so this is its reading, not the search. The second look ran 29 times, saved 3 answers and never led to an invented clause.

**On our golden set, 31 December.** On the 28 labelled questions, the flow gave no false clause in 10 and wrongly declined 1 of 18 (G48).

**On the desk's sealed test, 1 January.** The flow gave a false clause in 9 of 40 (23% ± 7) and wrongly declined 5 of 60. The limit was 6 of 40, so we did not meet this term. Our own no-clause questions had not warned us.

**After the official run, 1 January.** Our first guess was that the flow quotes a real clause that does not answer the question. We wrote 24 trap questions for that: no clause on the point, but a similar one nearby (`golden/trap_questions.json`). They were drafted with an AI assistant from the public agreements and are not labelled by two members. Then we tried a second reader, one more model call that sees only the question and the quotes.

| Questions | Submitted flow | With the second reader |
|---|---|---|
| 24 traps, false clauses | 1 | 0 |
| 24 older ones without a clause, false clauses | 0 | 0 |
| 49 older ones with a clause, answered | 47 | 47 |

The one it stopped (T04) asks about leaving without a reason; the flow had quoted leaving after a breach. For the first row the flow ran afresh. For the others we used its stored answers of 30 December. The second reader is safe on these questions, but one case does not prove that it helps. If the true rate on our traps were the 9 in 40 of the official test, we would see 1 or fewer in 24 only about 2 times in 100. So our traps are still easier than the desk's questions, and our guess does not explain the official result.

## 5. What we chose, and why

Decline in three cases: no readable file, no clause after reading every passage, or no quote that passes the check. Each gives its own reason. The words say what we did ("I read all 23 passages and found no clause"), not that no clause exists. If our file stops before its end, the answer says so. The page also offers the closest passage for a person to check.

## 6. What we gave up, and what would change our mind

We lose some answers that a person would find: 5 of 60 on the sealed test. The larger problem is the other side, 9 false clauses. The quote check proves that the words are real, not that they answer the question. We built a second reader for that, but left it off: the evidence is one case, and the official result belongs to the flow without it. Next we would ask the desk for new questions without a clause, written by its own people, and switch the second reader on if it brings the false clauses below 6 in 40 there.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | To add on the decision call |
| Who argued for another option, and which one? | To add on the decision call |
| Who decided? | Pritam, as owner |
| Who reviewed this record? | Om, in the pull request |

## 8. The answer in 60 seconds

A wrong no costs the desk ten minutes of reading. An invented clause costs its trust, and that is why it dropped the last tool. So when in doubt, we say no. But we earn that no: we read the whole agreement first, and we say how much we read. In our own tests that gave no false clause in 24 questions. On the desk's sealed test it gave 9 in 40, and the limit was 6. So we missed that term, and I say it openly. All its quotes were real words from the file, so the quote check alone is not enough. I then built a second reader that asks: does this quote answer exactly what was asked? It broke nothing, but on my own trap questions it had only one mistake to stop. That is not proof, so it is switched off, and I would test it next on new questions from the desk.
