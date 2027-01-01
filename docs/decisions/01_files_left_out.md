# Decision 1: Which files of the pack never reach the index, and by what rule?

| | |
|---|---|
| Owner | Om, Data Owner |
| Kind | Settle |
| Belongs to | R1, link A |
| Status | decided |

## 1. Why it matters to the desk

A wrong file in the index can be quoted with full confidence. An unsigned draft may say something the signed agreement does not.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Index every .txt file | No work, but a circular, a draft and a copy could be quoted |
| Remove files by hand | Quick once, but nobody can repeat it or check it |
| Rules in the ingest script | An hour of work; every skip has a reason in a report |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Project brief, page 7 | Work only from the zip, and nobody repairs a file by hand | The rule must live in code |

## 4. What we tested ourselves

`python -m src.ingest` opens 44 agreement-folder text files and keeps 40. Left out: one empty file (doc_3984), one office circular (doc_6592), one exact copy (doc_7080 of doc_1633) and one unsigned draft (doc_6887 of doc_3142), plus system files. The copy and the draft share more than 90% of their six-word runs with the file we keep.

## 5. What we chose, and why

Rules in the script. Skip system files, empty files, anything that says it is not an agreement, and the draft or copy of a pair that shares over 90%.

## 6. What we gave up, and what would change our mind

The agreement behind doc_3984 cannot be answered at all, so we decline. If the desk sends that file again, the same script picks it up.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | The brief says that nobody repairs a file by hand, so the rule had to be in code |
| Who argued for another option, and which one? | Nobody in the team argued for another one. The strongest alternative was to remove the four files by hand. It is quicker once, but nobody can repeat it or check it |
| Who decided? | Om, as owner of the decision |
| Who reviewed this record? | Adwin, in the pull request |

## 8. The answer in 60 seconds

Out of 44 agreement text files, we kept 40 and left 4 out: 1 empty file (`doc_3984`), 1 office circular (`doc_6592`), 1 exact copy (`doc_7080` of `doc_1633`), and 1 unsigned draft (`doc_6887` of `doc_3142`), plus system files. All filtering runs in `src/ingest.py` rather than by hand, and every skip is recorded in `ingest_report.csv`. The script skips empty files and short notes that state they are not agreements, and when two files share over 90% of their six-word runs it drops the draft or duplicate so only the signed agreement is indexed. That prevents quoting an unsigned draft or sending staff details from a circular, while declining cleanly on the empty file instead of guessing.
