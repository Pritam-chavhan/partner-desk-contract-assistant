# <Product name>: exit and renewal answers for the Partner Desk

<One paragraph, three sentences at most. Who asks, what the assistant returns, and what it refuses to do. Write it last, when you have the numbers.>

Build 4, Cohort 2, IIT Gandhinagar PG Diploma in AI-ML and Agentic AI Engineering. Amul is named to make the scenario concrete; Amul did not supply this project or its data. The situation and every business figure are invented for teaching. The agreement texts come from CUAD v1 (The Atticus Project, CC BY 4.0).

## Where we stand against the client's terms

Frozen-test run at tag `v1-freeze`, commit `<hash>`, written by `client/accept.py test`. Copy the numbers from `results/final/*.json`; never type them from memory.

| System | Quotes found in the cited file, at least 98% | Right clause (of 60), at least 60% | False clause (of 40), at most 15% | Register contradictions found (of 14), at least 10 | Personal data in model calls, none |
|---|---|---|---|---|---|
| Thin pipeline | | | | | |
| Final flow | | | | | |

<One sentence: what you recommend the desk does next, and the single number that decides it.>

## How to run it

```
pip install -r requirements.txt
python -m src.ingest                   # rebuild the clean corpus from the zip
python -m src.register_check           # list register rows that contradict their agreement
python -m src.flow --agreement AGR-4169 --ask "What renewal term follows the first term?"
sh run_golden.sh flow                  # answer the golden set and score every system
python -m pytest -q                    # the tests
```

There is no index to build: an agreement is cut and searched when the question arrives, inside one file.
`src/thin.py` and the first four systems need no key. The flow needs `OPENROUTER_API_KEY` and `MODEL` in `.env`.

<State how long each command takes on a 2-core Codespace and roughly what one question costs in tokens.>

## Context

<Your context diagram: the people who use the assistant, the systems around it and the trust boundary, with one sentence on what may cross it.>

## The flow

```mermaid
graph TD
    start([Question from the desk]) --> mask[mask: hide personal data]
    mask --> search[search: find passages in the agreement]
    search -->|passages| judge[judge: does a passage settle it?]
    search -->|none| decline[decline, with the reason]
    judge -->|yes| draft[draft: answer with quotes]
    judge -->|no| decline
    draft --> check[check: is each quote in the file?]
    check -->|all found| answer[answer, clause and file]
    check -->|not found, first try| draft
    check -->|not found, second try| decline
```

The flow is in `src/flow.py`. A model is used only in `judge` and `draft`. `check` is plain code, so the model cannot approve its own quote.

## The decisions behind it

<The three decisions a client should know about, one sentence each, with a link to its record in `docs/decisions/`. The full list is in `docs/DECISIONS.md`.>

## What we would not ship yet

<Three limits a client should know, each with the number or the example that shows it.>
