# Who did what

Marks are individual. Each member's marks rest on that member's own commits, reviews and answers. This file is the map that points to that evidence; the evidence itself is the git history.

## Rules every member follows

1. Commit under your own GitHub account, with the name and email of that account.
2. Every change lands through a pull request reviewed by a named teammate. Nobody merges their own pull request.
3. Work done in a pair carries a `Co-authored-by:` line in the commit message for the second person.
4. The team hands in one demo video of 3 to 4 minutes, made with an AI tool, in `video/`. Every member presents their own part to the panel.
5. Any member may be asked about any part of the project, so read every pull request your team merges and every decision record in `docs/decisions/`.

## Roles

| Role | Owns in code | Requirements | Decisions in `docs/DECISIONS.md` |
|---|---|---|---|
| Data Owner | Ingest, the data audit, the register check | R1, R2 | 1, 5 and 9: which files and register rows can be trusted |
| Retrieval Owner | Chunking, the index, retrieval, the thin pipeline | R3 | 2, 6 and 10: what the retriever returns, and how much of it |
| Evaluation Owner | The golden set, the evaluation log, the frozen-test runs | R4, R5 | 3, 7 and 11: whether a change is real or noise |
| Flow and Safety Owner | The LangGraph flow, the citation check, masking and the call log | R6, R7, R8 | 4, 8 and 12: when the assistant declines, and what may leave your code |

Team of three: the Retrieval Owner also takes R6, and the third member takes R7 and R8 with the evaluation work. A decision goes with its requirement.

## Members

Each member keeps their own page, so that everyone commits their own.

| Member | Role | Page |
|---|---|---|
| Pritam | Flow and Safety Owner | [docs/contributions/pritam.md](contributions/pritam.md) |
| Om | Data Owner | [docs/contributions/om.md](contributions/om.md) |
| Adwin | Retrieval Owner | [docs/contributions/adwin.md](contributions/adwin.md) |
| Rishabh | Evaluation Owner | [docs/contributions/rishabh.md](contributions/rishabh.md) |
