# Partner Desk Contract Assistant

**Try it in the browser:** https://partner-desk-one.vercel.app is a chat. Name a contract and ask about one rule. It runs the same flow, marks the clause in the contract, and warns when the second reader disagrees. Our test questions are there too, mistakes included.

**Ask about a partner agreement. Get the clause, word for word, or a plain "I found none".**

A partner agreement renewed itself for another year because someone opened the file 11 days too late. The Partner Desk holds 41 agreements, each drafted by a different law firm, and the answer to "can we leave, and by when?" sits in a different place in every one. This assistant finds it, proves it, and says no when there is nothing to find.

```
Desk    Can we walk away from the Purolator agreement
        without giving a reason?

Answer  "Either Party may terminate this Agreement, without cause,
        by giving two (2) years written notice"
        doc_2200.txt, clause 19.1
```

```
Desk    Does the mPhase agreement stop either side
        from selling competing products?

Decline I read all 12 passages of doc_1035.txt
        and found no clause on this point.
```

![The demo page: a question on the left, the clause marked in the agreement on the right](docs/demo.png)

## How it works

```mermaid
graph TD
    Q([Question]) --> M[Hide names,<br/>phones, accounts]
    M --> S[Search one<br/>agreement]
    S --> J{Does a passage<br/>settle it?}
    J -->|yes| D[Draft with<br/>quotes]
    J -->|not yet| R[Read the rest of<br/>the agreement]
    R --> J
    J -->|no, all read| N([Decline])
    D --> C{Is every quote<br/>in the file?}
    C -->|yes| A([Answer + clause])
    C -->|no, try once more| D
    C -->|still no| N
```

Three ideas carry the design:

1. **The model never marks its own work.** Plain code looks for every quoted word, in order, in the agreement. If it is not there, the answer does not leave.
2. **Saying no is a result.** Before it says no, the assistant reads the whole agreement. It says what it read, and offers the closest passage to check. A missed clause costs the desk time. An invented one costs trust.
3. **One agreement at a time.** The agreement number opens one file, and only that file is searched. The number comes from a register with mistakes in it, so a file is used only when both parties are named in it.

## Where we stand

We ran the desk's sealed test once, on 1 January 2027: 100 questions, 60 with a clause and 40 without. **The flow meets every term except one: it gives a false clause too often.**

| System | Quotes found in the file<br/>(at least 98%) | Right clause<br/>(at least 36 of 60) | False clause<br/>(at most 6 of 40) | Register errors found<br/>(at least 10 of 14) | Personal data sent<br/>(none) |
|---|---|---|---|---|---|
| Thin pipeline | 93 of 98 (95% ± 2), not met | 9 of 60 (15% ± 5), not met | 38 of 40 (95% ± 3), not met | 12, with 3 false alarms | no model used |
| **Final flow** | **64 of 64, met** | **53 of 60 (88% ± 4), met** | **9 of 40 (23% ± 7), not met** | **12, with 3 false alarms, met** | **none in 200 calls, met** |

Compared with the thin pipeline, the flow finds six times as many right clauses and gives a quarter of the false ones. It is still 3 above the limit of 6. We did not change the code and run it again: a test you have already seen is no longer a test.

Our own test has 28 questions, each on a different agreement. Rishabh and Om labelled them alone and agreed on 22 of 28 (Cohen's kappa 0.57).

| System | Right clause | False clause |
|---|---|---|
| Thin pipeline, no language model | 3 of 18 | 10 of 10 |
| Flow | 17 of 18 | 0 of 10 |

Such a good score made us suspicious, because the questions are ours. So we also wrote 21 fresh questions after the search was finished. The thin pipeline found 1 of 15 clauses, and gave a false one 6 times out of 6. The flow found 14 of 15 and gave no false one. One caution: we added the second look after we saw where these clauses sat, so for that one change the fresh set was not unseen. The official test was, and there the flow gave 9 false clauses in 40, after none in our own 24.

**What we found after the official run.** Our questions were short and pointed. The desk's public samples are broad and take the clause for granted ("What restriction on competing or on dealing in competing products does the agreement place on a party?"). So we wrote 50 practice questions in that style, 36 without a clause, and the same kind of mistake appeared. We then added a second reader, which asks whether the quoted words answer the exact question.

| 50 practice questions in the desk's style | False clause | Right clause |
|---|---|---|
| Submitted flow | 5 of 36 (14% ± 6) | 11 of 14 |
| With the second reader | 1 of 36 (3% ± 3) | 11 of 14 |

It also kept all 47 right answers on our older questions. **The second reader has not taken the desk's official test, so the official result above stands and the submitted flow runs without it.** It is in the code behind `--second-reader`, for the improved version. Decision 12 has the details and the limits of this evidence.

Each step and its error bar is in [docs/EVAL_LOG.md](docs/EVAL_LOG.md).

## Run it

```bash
pip install -r requirements.txt
python -m src.ingest               # rebuild the clean agreements from the zip
python -m src.register_check       # list register rows that contradict their agreement
python app.py                      # the demo page, at http://localhost:8000
python demo.py                     # the six demo steps in the terminal
python -m pytest -q                # the tests
```

Ask your own question:

```bash
python -m src.flow --agreement AGR-4169 --ask "What renewal term follows the first term?"
```

The flow needs a key and a model name in `.env` (copy `.env.example`). It works with any service that speaks the OpenAI format; we used `gemini-3.5-flash-lite`. The baseline in `src/thin.py` needs neither.

## When a partner changes hands

```bash
python -m src.partner_sold Purolator
```

One page for the Head of the desk: what each side may do when control changes, whether the agreement can be assigned, and what was paid in FY 2025-26. It uses the second reader, because an invented clause is the worst mistake here.

- **The clauses.** Our own questions hold 13 on control and assignment. With the second reader, the flow gave no false clause in the 8 without one, and found 4 of the 5 clauses. We used some of these questions while we built it, so this is not a sealed result.
- **The payments.** They are added up in code, and no ledger row goes to the model. The ledger has 5 payments posted twice and 4 reversals, so a plain sum is wrong. A second script gave the same total for all 41 agreement numbers. Dollars and rupees stay apart.

## What is where

| Path | What it does | Owner |
|---|---|---|
| `src/ingest.py` | Opens the desk's zip, repairs the files, leaves out copies and drafts | Om |
| `src/register_check.py` | Compares the hand-typed register with the agreements | Om |
| `src/retrieve.py`, `src/thin.py` | Cuts, searches and quotes. Our baseline | Adwin |
| `golden/`, `run_golden.sh` | Our own test questions and how we score | Rishabh |
| `src/flow.py`, `src/verify.py`, `src/mask.py` | The flow, the quote check and the masking | Pritam |
| `app.py`, `web/` | The demo page: ask, and see the clause lit up in the agreement | Pritam |
| `src/partner_sold.py` | The bonus page: a partner is bought, what now? | Pritam |
| `docs/decisions/` | Thirteen choices: the options, the evidence and the cost | All |

## What crosses the line

```mermaid
graph LR
    subgraph desk [Inside the desk]
        U[Analyst, managers,<br/>legal counsel] --> X[Assistant]
        X --> F[(Agreements)]
        X --> R[(Register)]
    end
    X -->|agreement text,<br/>masked question| L[Hosted model]
    L -->|draft answer| X
```

Agreement text is public, so it may be sent. Questions are masked first. Names, phone numbers, account numbers and register rows never leave. Every call is logged, and the client's checker reads that log. The full rules are in [docs/DATA_RULES.md](docs/DATA_RULES.md).

## What we would not ship yet

- **Questions with no clause behind them.** Roughly one time in four, the flow then quotes a real clause that does not answer the question. The quote check cannot see this, because the words are in the file. Until it is fixed, a person must read the marked clause before anyone relies on it.
- **Wording outside our topic list.** Search knows how contracts phrase 21 topics. On 15 fresh questions the list did not help, and four clauses were outside the first ten passages. The second look is there for these.
- **Indirect questions.** Two of 49 clauses were missed with the text in front of the model. One question asked what a partner pays "if its deliveries keep failing", and the clause says "Monthly Performance Failures".
- **Two partners in one question.** The assistant answers for one agreement at a time.
- **Names in small letters.** "Ask Kiran" is hidden. "ask kiran" would pass.
- **Files we only have in part.** `doc_4857.txt` stops in mid-sentence. We say so when we find nothing in it.

## Credits

Build 4, PG Diploma in AI-ML and Agentic AI Engineering, IIT Gandhinagar, Cohort 2. By Pritam Chavhan, Om, Adwin and Rishabh.

Agreement texts: CUAD v1, The Atticus Project, CC BY 4.0, cleaned by our script. Amul is named to make the case concrete. It did not supply this project or its data, and the desk, its people and every business figure are invented for teaching.
