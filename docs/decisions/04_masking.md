# Decision 4: What does masking look for, in what order, and what would it miss?

**DRAFT for Pritam. Check every line, change what you disagree with, fill sections 7 and 8, then delete this line.**

| | |
|---|---|
| Owner | Pritam, Flow and Safety Owner |
| Kind | Settle |
| Belongs to | R8, link B |
| Status | open |

## 1. Why it matters to the desk

Counsel will not sign off if one name or phone number of the desk leaves our code.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Patterns only | Finds e-mails and numbers, misses names |
| Patterns, then known names, then name-shaped text | Uses the names in the hand-over; misses new names without a title |
| A named-entity model as well | Finds more names, but also hides party names that the search needs |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 8 | Patterns, business rules and named-entity recognition, in that order of trust | Start with what code can prove |
| TO FILL by Pritam: your own source | | |

## 4. What we tested ourselves

The client's checker on the 8 mails: 7 e-mails, 11 numbers and 7 names before; 0 after. On the register and ledger text: 4, 348 and 4 before; 0 after.

## 5. What we chose, and why

E-mails, bank codes, numbers of ten digits or more, then names. E-mails go first because they contain names. An agreement number has four digits, so it survives.

## 6. What we gave up, and what would change our mind

It misses a new person with no title, a known name in small letters, and numbers under ten digits. If such a case appears in a real mail, we would add a named-entity step with a list of party names to keep.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | TO FILL |
| Who argued for another option, and which one? | TO FILL. Write "nobody" if nobody did |
| Who decided? | TO FILL |
| Who reviewed this record? | TO FILL |

## 8. The answer in 60 seconds

*A draft to start from. Say it aloud, then rewrite it the way you talk.*

Masking runs before any model call, in a fixed order: e-mails, bank codes, long numbers, then names. E-mails go first because a name hides inside them. On the eight real mails the client's checker found 25 pieces of personal data before masking and none after. It is not perfect. A new name with no title, like "ask Kiran", would pass. We say that openly, and the call log lets anyone check.
