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

The one it stopped (T04) asks about leaving without a reason; the flow had quoted leaving after a breach. One case proves little, and the traps did not reproduce the official failure. So how hard a question is was not the whole story.

**Then we looked at the wording.** Our questions are short and pointed. The desk's public samples in `client/sample_questions.jsonl` are broad and take the clause for granted. We wrote 50 questions in that style (`golden/desk_style_questions.json`): 36 without a clause and 14 with one. Half were for improving the second reader and half only for checking it. In the end we did not change it after seeing results.

| Desk-style questions | Submitted flow | With the second reader |
|---|---|---|
| False clause, practice half | 3 of 18 | 0 of 18 |
| False clause, check half | 2 of 18 | 1 of 18 |
| False clause, both | 5 of 36 (14% ± 6) | 1 of 36 (3% ± 3) |
| Right clause, both | 11 of 14 | 11 of 14 |

The five mistakes are of three kinds. Asked for a right to leave without a reason, the flow quoted a right not to renew (DN13, DN14). Asked for a limit on the amount of damages, it quoted a clause that excludes indirect damages (DN26, DN27). Asked what happens when a party is sold, it quoted the clause on assignment (DN19). The second reader stopped all but DN14.

Three limits of this evidence. The numbers are small. The questions and their labels were drafted with an AI assistant from the public agreements, and two members have not labelled them. And some cases can be argued: a lawyer might count a ban on indirect damages as a limit. We cannot say that these are the mistakes of the official run, because the desk's scorer gives totals only.

## 5. What we chose, and why

Decline in three cases: no readable file, no clause after reading every passage, or no quote that passes the check. Each gives its own reason. The words say what we did ("I read all 23 passages and found no clause"), not that no clause exists. If our file stops before its end, the answer says so. The page also offers the closest passage for a person to check.

## 6. What we gave up, and what would change our mind

We lose some answers that a person would find: 5 of 60 on the sealed test. The larger problem is the other side, 9 false clauses. The quote check proves that the words are real, not that they answer the question. The second reader closes most of that gap in our own tests, for one more model call per answer. The submitted flow runs without it, because the official result belongs to that flow and each system gets one official run. We would switch it on in the improved version. We would drop it if new questions labelled by two members, or by the desk, showed that it declines more right answers than it stops false ones.

Two right answers are still lost on the desk-style questions. In DY07 the clause gives the right to leave but no notice period, and the judge wanted both. In DY10 the model shortened the quote with dots, and the quote check refused it twice. The third miss, DY02, is our marking: the quote is from the right clause but stops one word before the words we had marked. We left the count at 11.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The brief: a missing answer must have its own path in the flow |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to give a best guess and mark it as unsure. The last tool lost the desk’s trust with one invented clause |
| Who decided? | Pritam, as owner of the decision |
| Who reviewed this record? | Om, in the pull request |

## 8. The answer in 60 seconds

A wrong no costs the desk ten minutes of reading. An invented clause costs its trust, and that is why it dropped the last tool. So when in doubt, we say no. But we earn that no: we read the whole agreement first, and we say how much we read. In our own tests that gave no false clause in 24 questions. On the desk's sealed test it gave 9 in 40, and the limit was 6. So we missed that term, and I say it openly. All its quotes were real words from the file, so the quote check alone is not enough. We then saw that the desk words its questions more broadly than we did. On 50 practice questions in that style the flow made the same kind of mistake, 5 in 36. A second reader, which asks whether the quote answers the exact question, brought that to 1 and lost no right answer. It has not taken the official test, so I do not claim that it passes. It is for the improved version.
