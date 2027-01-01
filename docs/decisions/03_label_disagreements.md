# Decision 3: What happens to a question on which your two labellers disagree?

| | |
|---|---|
| Owner | Rishabh, Evaluation Owner |
| Kind | Settle |
| Belongs to | R4, link E |
| Status | decided |

## 1. Why it matters to the desk

A wrong label in our test makes a good system look bad, or a bad one look good.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Drop the question | Easy; removes the hard cases the desk cares about |
| Take the more senior label | Fast; hides a real doubt |
| Read the agreement together and record why | A few minutes each; keeps the question and the first labels |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `golden/README.md` in the kit | Label alone, then settle by reading together | First labels are kept, so kappa is honest |

## 4. What we tested ourselves

Rishabh and Om labelled 28 questions alone on 31 December. They agreed on 22 of 28: raw agreement 79%, 50% expected by chance, Cohen's kappa 0.57. That leaves 6 to settle: G10, G16, G17, G38, G46 and G50. In all six, one of them had missed a clause.

There was a seventh. On G25 both said "no clause", but the draft pointed to one, and section 3.01(a) does let either side leave on 30 days of written notice. This check favours the draft: if both had wrongly agreed with it, nobody would have noticed.

The seven final labels, each with its clause and the reason, are in `golden/settled.csv`.

## 5. What we chose, and why

Settle by reading together. `golden/build_golden.py` stops until each disagreement has a final label and a reason in `golden/settled.csv`.

## 6. What we gave up, and what would change our mind

It takes time from two people. If a question stays unclear after reading, it is a bad question and we would rewrite it for both to label again.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The kit asks for it: label alone, then settle by reading together |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to drop the six questions. In all six a real clause had been missed, so they were our most useful ones |
| Who decided? | Rishabh, as owner of the decision |
| Who reviewed this record? | Om in the first pull request, Pritam in the last one |

## 8. The answer in 60 seconds

Two of us have labelled every question alone. When we disagree on a question, we do not vote and we do not drop the question. We open the agreement together, find the words, and write down why. The first labels stay as they were, so our kappa is honest. Dropping the hard questions would have been quicker, but those are exactly the ones the desk will ask.
