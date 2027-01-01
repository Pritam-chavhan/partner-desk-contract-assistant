# Decision 9: Some register rows are wrong. How far do you trust the register to pick the file for a question?

| | |
|---|---|
| Owner | Om, Data Owner |
| Kind | Argue |
| Belongs to | R2, link B |
| Status | decided |

## 1. Why it matters to the desk

If the row points to the wrong file, every quote is real but comes from another partner's agreement.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Always trust the row | Simple; a wrong row gives a confident wrong answer |
| Never trust it, search all agreements | Safe from register errors, but two agreements of one partner can be mixed up |
| Trust it only if both parties are named in that file | Small extra check; falls back to a search by party names |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 7 | "Where the two differ, the agreement wins" | The register is a pointer, not proof |

## 4. What we tested ourselves

A dry run on a made-up register with one wrong file reference: the row was sent to the right file and flagged. On the real pack two rows were sent to another file (AGR-8142, AGR-9075), and one number has no file at all (AGR-5905).

## 5. What we chose, and why

Trust, but check. The listed file is used only when the parties are really in it. If no file fits, the assistant declines.

## 6. What we gave up, and what would change our mind

A row where the party name is also wrong may find no file and be declined. That costs time, not trust.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The brief: where the two differ, the agreement wins |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to ignore the register and search every agreement for the two names. Two agreements of one partner could then be mixed up |
| Who decided? | Om, as owner of the decision |
| Who reviewed this record? | Adwin, in the pull request |

## 8. The answer in 60 seconds

Because the register was typed by hand and the agreement always takes precedence, we treat the listed file reference as a pointer rather than proof. In `src/register_check.py`, `match_files()` checks the opening and signature sections of the listed file and trusts it only when both named parties actually appear there. When they do not, it falls back to searching the cleaned agreements by party names, which redirected two mispointed rows (`AGR-8142` and `AGR-9075`) to their actual contracts. When no file fits—such as `AGR-5905`, whose file does not exist in the pack—the assistant declines rather than returning a confident quote from another partner's agreement.
