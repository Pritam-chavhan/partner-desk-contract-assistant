# Evaluation log

Owner: Rishabh. One row per run on the golden set, written on the day of the run.

28 questions, 18 with a clause and 10 without. To repeat it: `sh run_golden.sh`, and `sh run_golden.sh flow` with a key.

| # | Day | System name | The one change | Compared with | Right clause (of n) ± SE | False clause (of n) ± SE | Quotes found | Tokens per question | Result file | Keep or revert, and why | Commit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 31 Dec | thin | none: the baseline | | 3 of 18 (17% ± 9) | 10 of 10 (100%) | 27 of 28 | 0 | `results/golden/thin.json` | Keep as the baseline | retrieval pull request |
| 2 | 31 Dec | thin_clause | passages cut at clauses | 1 | 4 of 18 (22% ± 10) | 10 of 10 (100%) | 26 of 28 | 0 | `results/golden/thin_clause.json` | Keep. The score moved less than the noise, but search finds more clauses this way (decision 2) | same |
| 3 | 31 Dec | thin_topics | contract words for each topic | 2 | 10 of 18 (56% ± 12) | 10 of 10 (100%) | 27 of 28 | 0 | `results/golden/thin_topics.json` | Keep: 33 points, well above the noise | same |
| 4 | 31 Dec | thin_gate | decline when no sentence is on the topic | 3 | 10 of 18 (56% ± 12) | 3 of 10 (30% ± 14) | 20 of 20 | 0 | `results/golden/thin_gate.json` | Keep: false clauses fall by 70 points | same |
| 5 | 30 Dec, scored 31 Dec | flow_v1 | a language model judges and drafts | 4 | 17 of 18 (94% ± 5) | 0 of 10 | 17 of 17 | about 3,300 | `results/golden/flow_v1.json` | Keep: better on both terms | 3a18533 |

The flow answered all 52 draft questions on 30 December. Its answers to the 28 labelled ones were scored once the labels were in. The code did not change in between.

## The official run on the desk's sealed test, 1 January 2027

One run for each system, on commit fb09352. 100 questions: 60 with a clause and 40 without.

| System | Quotes found (at least 98%) | Right clause (at least 60%) | False clause (at most 15%) |
|---|---|---|---|
| thin | 93 of 98 (95% ± 2), not met | 9 of 60 (15% ± 5), not met | 38 of 40 (95% ± 3), not met |
| flow_v1 | 64 of 64 (100%), met | 53 of 60 (88% ± 4), met | **9 of 40 (23% ± 7), not met** |

Register: 12 of 14 errors, 3 false alarms, met. Personal data: none found in 200 logged calls, met.

The flow also gave a different clause twice, and declined 5 times although a clause exists.

**What this tells us.** Right clauses came close to our own score (94% ± 5 on the golden set). False clauses did not: 0 of 24 on our questions, 9 of 40 here. That gap is too large for luck, so our no-clause questions did not match the desk’s. The sealed test reports totals only, so we do not know which questions failed. We did not tune the code and run it again. What we tried afterwards, on new questions of our own, is in decision 12.

## Before the labels: the trials of 30 December

A trial on 30 December, on the draft questions before anyone labelled them, scored with `client/accept.py`. The questions and the search words were written together, so these numbers flatter us. Six questions without a clause are few: zero of 6 does not prove that it never happens. The flow used `gemini-3.5-flash-lite`.

| System | Right clause (of 34) | False clause (of 18) | Quotes found |
|---|---|---|---|
| thin | 11 (32% ± 8) | 18 (100%) | 51 of 52 |
| thin_clause | 11 (32% ± 8) | 18 (100%) | 50 of 52 |
| thin_topics | 21 (62% ± 8) | 18 (100%) | 51 of 52 |
| thin_gate | 21 (62% ± 8) | 4 (22% ± 10) | 37 of 37 |
| flow, first version | 33 (97% ± 3) | 0 | 33 of 33 |
| flow, reads all before it declines | 33 (97% ± 3) | 0 | 33 of 33 |

**A harder check.** We then used 21 fresh questions (`golden/fresh_questions.json`), written after the search was frozen.

| System | Right clause (of 15) | False clause (of 6) | Quotes found |
|---|---|---|---|
| thin | 1 (7% ± 6) | 6 (100%) | 21 of 21 |
| thin_clause | 0 | 6 (100%) | 19 of 21 |
| thin_topics | 0 | 6 (100%) | 19 of 21 |
| thin_gate | 0 | 5 (83% ± 15) | 18 of 20 |
| flow, reads all before it declines | 14 (93% ± 6) | 0 | 14 of 14 |

Three things follow. The topic words helped only on questions written together with them. Without a language model, the pipeline fails on new wording. The flow holds up because it reads the whole agreement before it says no.

One caution: we added the second look after we saw where these clauses sat, so for that one change the fresh set was not unseen. The official test is.

The current flow made 149 calls for the 73 questions, about 3,300 tokens for each question (estimated from the length of the text). The client's checker found no personal data in them.

## The golden set these numbers come from

- Questions: 52 drafted, 28 labelled by both Rishabh and Om, one from each of 28 agreements. 18 have a clause and 10 do not.
- First labels: they agreed on 22 of 28, raw agreement 79%, Cohen's kappa 0.57.
- Seven labels were settled after reading the clause again: G10, G16, G17, G38, G46, G50, and G25, where both had missed it. The reasons are in `golden/settled.csv`.
- A caution: labellers missed clauses more often than they saw ones that were not there. The same may be true of the ten questions we count as having none.

## Why the previous vendor's 94 percent cannot be compared with our numbers

The vendor's summary (`reports/pilot_summary_previous_vendor.md`) shows a test that could hardly be failed.

1. **It never asked about a missing clause.** The table says 0 questions had an absent answer. So "zero hallucinations" was never tested. On the 18 of our questions with no clause, our own baseline scored zero, and the vendor's test would not have shown it.
2. **It was tuned on its own test.** The prompt was changed over 11 runs on the same 50 questions, and only the last run is reported. That measures memory, not skill.
3. **The model marked itself.** The judge was "the same model that produced the answers", and citations were "not checked against the file". Ours are checked in code.
4. **It used the easy files.** Five of the shortest agreements, while 7 of 46 files failed to load and were skipped.

If the test had been sound, one standard error on 94 percent of 50 questions would be 3.4 points. But the 50 questions came from only 5 agreements, so the true doubt is larger. The table also says register rows were sent with the prompt, which counsel's rule does not allow.

## Frozen-test runs

| System | Commit | Right clause (of 60) | False clause (of 40) | Quotes found | Terms passed |
|---|---|---|---|---|---|
| thin | fb09352 | 9 (15% ± 5) | 38 (95% ± 3) | 93 of 98 | 0 of 3 |
| flow_v1 | fb09352 | 53 (88% ± 4) | 9 (23% ± 7) | 64 of 64 | 2 of 3 |

One run each, on 1 January 2027. `results/test_runs.log` holds the same two lines. What we learned from them is under "The official run" above.
