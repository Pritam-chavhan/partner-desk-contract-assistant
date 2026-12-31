# Decision 8: What checks a draft before it leaves, and how many tries does the flow get?

| | |
|---|---|
| Owner | Pritam, Flow and Safety Owner |
| Kind | Measure |
| Belongs to | R7, link D |
| Status | decided |

## 1. Why it matters to the desk

The desk's first term is that every quote is in the file. A model cannot be the judge of its own quote.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Ask the model whether the quote is right | One more call; the same model can be wrong twice |
| Allow a near match, as the scorer does at 80% | Passes more drafts; a changed number could slip through |
| Every word in order, in code | Strict; a correct but trimmed quote gets a second try |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `client/accept.py` | How the scorer matches a quote | Case and punctuation do not matter, words do |
| Project brief, page 9 | "An ATM stops after a few wrong PINs" | The loop needs an end |

## 4. What we tested ourselves

Tests show that a quote with "two (2)" in place of "one (1)" is refused, and that the flow stops after two drafts. In the trial with gemini-3.5-flash-lite, all 47 drafts passed the check at the first try, so the second try was never needed.

**On our golden set, 31 December.** On the 28 labelled questions, all 17 answers carried quotes that are in the file (17 of 17).

## 5. What we chose, and why

Every word in order, in code, and two tries. The second try is told which quote failed. The answer carries the file's own wording, not the model's copy.

## 6. What we gave up, and what would change our mind

A few good answers are declined. The second try has not earned its place yet. We keep it because a weaker model may need it, and it costs nothing when unused.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | It was in the first version of the flow (see `ai/`), and our tests kept it |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was the 80% match that the scorer uses. A changed number could pass it |
| Who decided? | Pritam, as owner of the decision |
| Who reviewed this record? | Om, in the pull request |

## 8. The answer in 60 seconds

The model does not mark its own homework. Plain code takes each quote and looks for every word, in order, in the agreement. One changed word and it fails. A failed quote gets one more try, then we decline. In our trial all 47 quoted answers passed first time, so the second try has not earned its place yet. We keep it for weaker models, and it costs nothing when it is not used.
