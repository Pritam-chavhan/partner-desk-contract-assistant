# Decision 5: What tells a real contradiction in the register from one fact written two ways?

| | |
|---|---|
| Owner | Om, Data Owner |
| Kind | Measure |
| Belongs to | R2 |
| Status | decided |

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
| Whose idea was the option we chose? | The brief points out that one law is written three ways, so both sides must be put in one form first |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to stop at the first version: 10 found and 1 false alarm. We kept the later one, 12 and 3, because both numbers are inside the limits |
| Who decided? | Om, as owner of the decision |
| Who reviewed this record? | Adwin, in the pull request |

## 8. The answer in 60 seconds

Comparing raw strings flags valid rows because dates appear as Excel serial numbers, short forms like `31-Jan-99`, or numeric dates, and one governing law can be written as "NY", "State of New York", or "New York (US)". In `src/register_check.py`, we normalize both the register row and the agreement text into a single canonical date or jurisdiction before comparing, accepting ambiguous numeric dates both ways and staying silent whenever either side cannot be read cleanly (such as `doc_9042`, which has no signing date). Adding short dates and state abbreviations moved detection from 10 to 12 of the 14 wrong rows with 3 false alarms, keeping both missed errors and wasted reviews within the desk's limits.
