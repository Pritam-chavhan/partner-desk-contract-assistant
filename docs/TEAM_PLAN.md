# Team plan

**Deadline: Friday 1 January 2027, 12 noon.** The tag `v1-freeze` must be on `main` by then. Live demo: Saturday 2 January (tentative).

The roles below are a proposal. Swap them if someone prefers another, then update `docs/DECISIONS.md` as well.

| Member | Role | Builds | Decisions |
|---|---|---|---|
| Om | Data Owner | `src/ingest.py`, `src/register_check.py`, `docs/DATA_AUDIT.md` (R1, R2) | 1, 5, 9 |
| Adwin | Retrieval Owner | `src/index.py`, `src/retrieve.py`, `src/thin.py` (R3) | 2, 6, 10 |
| Rishabh | Evaluation Owner | `golden/golden_set.jsonl`, `docs/EVAL_LOG.md`, the official runs (R4, R5) | 3, 7, 11 |
| Pritam | Flow and Safety Owner | `src/flow.py`, `src/verify.py`, `src/mask.py`, `docs/DATA_RULES.md` (R6, R7, R8) | 4, 8, 12 |

## How the parts join

Keep these names and shapes, and each person can work without waiting for the others.

| Who gives it | What | Shape |
|---|---|---|
| Om | Clean agreements | `data/clean/doc_5288.txt`, UTF-8, one file per agreement, original file name |
| Om | Agreement number to file | `data/clean/agreements.json`: `{"AGR-4169": "doc_5288.txt", ...}` |
| Om | `read_file(name)` in `src/ingest.py` | returns the full clean text of one agreement |
| Adwin | `search(question, agreement_id)` in `src/retrieve.py` | returns `(file name, [passage, passage, ...])`. No match: `("", [])` |
| Pritam | `python -m src.flow --questions FILE --out FILE` | writes answers in the client's format |

## What each person does

### Om: clean the data
1. Write `src/ingest.py`. It opens the zip in code, including the second zip inside it, and writes `data/clean/`. Nothing is fixed by hand.
2. Look for: empty files, very short files, files that are not agreements, the same agreement twice, files that stop midway, wrong text encoding, page headers inside clauses, words broken across lines, and text written to instruct a model.
3. Write each kind of damage in `docs/DATA_AUDIT.md` with proof. At least **8 kinds**.
4. Write `src/register_check.py`. It compares date, law, party and file in the register with the agreement, and writes `results/register_check.csv`. "NY" and "State of New York" are the same law, not an error.
5. Check with `python client/accept.py register --file results/register_check.csv`. Target: 10 of 14 found, at most 5 false alarms.

### Adwin: find the clause
1. Cut each agreement into passages. Start simple, for example by clause headings.
2. Write `search()` with keyword search (BM25) first. Limit it to the one agreement that is asked about.
3. Write `src/thin.py`: question in, one to three quotes or a decline out, for a whole file of questions. This is the baseline, so keep it plain. Use `ask_model` in `src/model.py` and `mask` in `src/mask.py`.
4. After the baseline is scored, try **one change at a time**: dense search, both together (RRF), another passage size, another k.
5. Embedding calls also go through `logged_call`, and the question is masked first.

### Rishabh: measure it
1. Write at least **24 questions over at least 10 agreements**, and at least **8 must have no clause**. Aim for 30 or more, because the error bar is smaller.
2. You and Om each label every question alone, without looking at the other's label. Then settle the differences together.
3. Do not open `client/frozen_test.jsonl` for ideas, and do not use the public CUAD labels.
4. Score the thin pipeline first. That is row 1 of `docs/EVAL_LOG.md`. Then score at least 3 single changes, each with its standard error and keep or revert.
5. At the freeze, run the official test **once** for `thin` and once for the final flow.

### Pritam: decide, prove and protect
1. The flow, the quote check and the masking are written and tested (`tests/`). Read every line until you can explain it without notes.
2. Agree `docs/DATA_RULES.md` with the team **before the first model call**.
3. Join the flow to Om's and Adwin's parts, then run it on Rishabh's golden set.
4. Tune when it declines (decision 12), using the golden set only.

## Timeline

| When | What must be on `main` |
|---|---|
| Wed 30 Dec, tonight | Everyone added to the repo, roles agreed, data rules agreed, ingest opens every file |
| Thu 31 Dec, 2 pm | Clean corpus, `search()`, thin pipeline, golden set labelled, baseline scored, decisions 1 to 4 |
| Thu 31 Dec, 10 pm | Flow joined, 3 measured changes, register check, decisions 5 to 8, video chapters recorded |
| Fri 1 Jan, 9 am | Official runs, README table, decisions 9 to 12, video joined |
| Fri 1 Jan, 11 am | Tag `v1-freeze`. One hour is left as a buffer |

## Rules that cost marks if we forget them

- Commit from your **own** GitHub account. Marks come from your own commits, reviews and video chapter.
- Every change is a pull request, and a **teammate** merges it. Nobody merges their own.
- Write decision records yourself, on the day. The course says an AI assistant does not write them.
- Never paste into an AI chat: keys, the register, the ledger, the mails, or the 100 test questions. Agreement text is fine.
- Save AI chats that shaped the work in `ai/`.
