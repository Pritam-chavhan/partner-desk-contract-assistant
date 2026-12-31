# Decision 5: What tells a real contradiction in the register from one fact written two ways?

| | |
|---|---|
| Owner | Om, Data Owner |
| Kind | Measure |
| Belongs to | R2 |
| Status | open |

## 1. Why it matters to the desk

A false alarm sends someone to read an agreement for nothing. A missed error leaves a wrong date in front of a manager.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Compare the text as typed | Almost every row looks wrong, because dates and laws are written several ways |
| Turn both sides into one form, then compare | Needs a date reader and a list of places; may miss a rare form |
| Ask a language model for each row | Register rows are the desk's data and would need masking; harder to repeat |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 7 | One law written three ways, dates in three formats | Normalise before comparing |

## 4. What we tested ourselves

Unit tests read three date forms, Excel day numbers and three spellings of one law. On the real pack, first run: 10 of 14 found, 1 false alarm. After reading dates such as 31-Jan-99 and short state names: 12 of 14 found, 3 false alarms (`python client/accept.py register --file results/register_check.csv`).

## 5. What we chose, and why

One form for each fact, then compare. When we cannot read a fact on either side we say nothing.

## 6. What we gave up, and what would change our mind

We miss errors in agreements whose date or law we cannot read, for example doc_9042, which gives no signing date. The last change found 2 more errors and added 2 false alarms. Both numbers are inside the limits the desk set.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | To add on the decision call |
| Who argued for another option, and which one? | To add on the decision call |
| Who decided? | To add on the decision call |
| Who reviewed this record? | Adwin, in the pull request |

## 8. The answer in 60 seconds

"NY", "State of New York" and "New York (US)" are one law written three ways, not three errors. So we first turn dates and laws into one form, and only then compare. That found 12 of the 14 wrong rows, with 3 false alarms. When we cannot read a fact on one side, we stay silent. A false alarm sends someone to read a contract for nothing.
