# Decision 9: Some register rows are wrong. How far do you trust the register to pick the file for a question?

| | |
|---|---|
| Owner | Om, Data Owner |
| Kind | Argue |
| Belongs to | R2, link B |
| Status | open |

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
| Whose idea was the option we chose? | To add on the decision call |
| Who argued for another option, and which one? | To add on the decision call |
| Who decided? | To add on the decision call |
| Who reviewed this record? | Adwin, in the pull request |

## 8. The answer in 60 seconds

The register is a pointer, not proof. It was typed by hand and some rows are wrong. So we use the file it names only if both parties really appear in that file. If they do not, we look for the file that fits. That moved two rows to the right agreement. One number points to a file that does not exist, and there we decline. Trust it blindly, and you get a perfect quote from the wrong partner's contract.
