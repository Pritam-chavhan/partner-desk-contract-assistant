# Decision 4: What does masking look for, in what order, and what would it miss?

| | |
|---|---|
| Owner | Pritam, Flow and Safety Owner |
| Kind | Settle |
| Belongs to | R8, link B |
| Status | decided |

## 1. Why it matters to the desk

Counsel will not sign off if one name or phone number of the desk leaves our code.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Patterns only | Finds e-mails and numbers, misses names |
| Patterns, then known names, then name-shaped text | Uses the names in the hand-over; misses new names without a title |
| All of that, then hide capitalised words that no agreement uses | Catches new names; may hide a product name or a misspelt party |
| A named-entity model as well | Finds more names, but also hides party names that the search needs |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 8 | Patterns, business rules and named-entity recognition, in that order of trust | Start with what code can prove |

## 4. What we tested ourselves

The client's checker on the 8 mails: 7 e-mails, 11 numbers and 7 names before; 0 after. On the register and ledger text: 4, 348 and 4 before; 0 after. The list of names comes from the same hand-over, so this test flatters us.

A harder test: 30 common first names that are not in the hand-over, each in "<name> asked if the Purolator agreement renews". Without the last step, 0 of 30 were hidden. With it, 30 of 30. It changed none of our 73 questions, so party names survive.

## 5. What we chose, and why

E-mails, bank codes, numbers of ten digits or more, names we know, then capitalised words that no agreement uses. E-mails go first because they contain names. An agreement number has four digits, so it survives.

## 6. What we gave up, and what would change our mind

It misses a new name in small letters ("ask deepika"), a name that is also a word ("Mark"), and numbers under ten digits. It may hide a product name or a misspelt party, and the agreement number still finds the right file. If names get through in real mails, we would add a named-entity step.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The brief gives the first steps: patterns, then rules. The last step came from our own test with 30 new names |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was a named-entity model. It would also hide party names, which the search needs |
| Who decided? | Pritam, as owner of the decision |
| Who reviewed this record? | Om, in the pull request |

## 8. The answer in 60 seconds

Masking runs before any model call, in a fixed order: e-mails, bank codes, long numbers, then names. E-mails go first because a name hides inside them. The client's checker found 25 pieces of personal data in the eight real mails before masking, and none after. But we had built the list of names from those same mails, so that test was too kind. So we tried 30 first names it had never seen. It missed all 30. Now a capitalised word that no agreement uses is hidden too, and it catches all 30. It still misses a name in small letters, and a name that is also a word, like Mark.
