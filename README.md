# Partner Desk Contract Assistant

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

**Try it in the browser: https://partner-desk-one.vercel.app**

![The chat: a question and its answer on the left, the clause marked in the contract on the right](docs/chat.jpg)

Build 4 of the PG Diploma in AI-ML and Agentic AI Engineering at IIT Gandhinagar, Cohort 2, January 2027.

| Member | GitHub | Role and own page | Built | Decisions |
|---|---|---|---|---|
| Pritam Chavhan, team lead | [@Pritam-chavhan](https://github.com/Pritam-chavhan) | [Flow and Safety Owner](docs/contributions/pritam.md) | The flow, the quote check, the masking, the chat | 4, 8, 12, 13 |
| Om Rohamare | [@OmRohamare](https://github.com/OmRohamare) | [Data Owner](docs/contributions/om.md) | The clean agreements, the register check | 1, 5, 9 |
| Adwin Justa Manuel | [@AJ913](https://github.com/AJ913) | [Retrieval Owner](docs/contributions/adwin.md) | The passages, the search, the baseline | 2, 6, 10 |
| Rishabh Kothari | [@Rishabh-Kothari-tech](https://github.com/Rishabh-Kothari-tech) | [Evaluation Owner](docs/contributions/rishabh.md) | The test questions, the scores, the official run | 3, 7, 11 |

**On this page:** [Business architecture](#business-architecture) · [How it works](#how-it-works) · [Technical architecture](#technical-architecture) · [Where we stand](#where-we-stand) · [Where to find each requirement](#where-to-find-each-requirement) · [Run it](#run-it) · [The chat](#the-chat) · [When a partner changes hands](#when-a-partner-changes-hands) · [Our decisions](#our-decisions) · [What is where](#what-is-where) · [What crosses the line](#what-crosses-the-line) · [What we would not ship yet](#what-we-would-not-ship-yet)

## Business architecture

The green steps are done by the assistant. People do the rest.

```mermaid
flowchart TD
    A([Business Manager identifies a contract-related requirement])
    B[Submit request to Partner Desk]
    C[Desk Analyst identifies the relevant agreement]
    D[Desk Analyst asks the assistant about that agreement]
    P[Assistant hides personal data and searches the agreement]
    E{Did it find a clause and prove the quote?}
    Q[Assistant shows the clause, word for word]
    R[Assistant says it found none and how much it read]
    S[Desk Analyst checks the result in the agreement]
    T{Is the point clear?}
    F[Record the relevant terms and any notice deadline, or that no clause was found]
    G[Escalate to Legal Counsel]
    H[Legal Counsel reviews and provides guidance]
    I[Prepare findings for management]
    J[Manager evaluates the options, such as renewal or exit]
    K{Is a business decision approved?}
    L[Proceed with the approved action]
    M[Request further review or clarification]
    N([Record decision and update business records])

    A --> B --> C --> D --> P --> E
    E -->|Yes| Q --> S
    E -->|No| R --> S
    S --> T
    T -->|Yes| F --> I
    T -->|No or unclear| G --> H --> I
    I --> J --> K
    K -->|Yes| L --> N
    K -->|No| M --> D

    classDef assistant fill:#d9f2e3,stroke:#2e7d51,color:#123524
    class P,E,Q,R assistant
```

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

## Technical architecture

The same flow with its real files: what is stored, where personal data is hidden, where the model is called and where quotes are checked.

```mermaid
flowchart TD
    subgraph PREP["1 · Prepare the data, run once: python -m src.ingest"]
        ZIP[("handover/partner_desk_handover.zip<br/>contracts, register, ledger, mails")]
        ING["src/ingest.py<br/>repair the text,<br/>drop copies and drafts"]
        REG["src/register_check.py<br/>link each agreement<br/>number to its file"]
        CLEAN[("data/clean/<br/>doc_*.txt, agreements.json, ingest_report.csv")]
        ZIP --> ING --> REG --> CLEAN
    end

    subgraph ASK["2 · Ask a question"]
        WEB(["web/index.html<br/>agreement number<br/>and question"])
        APP["app.py<br/>local server, port 8000"]
        WEB -->|POST /ask| APP
    end

    subgraph FLOW["3 · Answer it: src/flow.py (LangGraph)&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;"]
        MASK["MASK · src/mask.py<br/>hide names, e-mails,<br/>bank codes, long numbers"]
        SEARCH["SEARCH · src/retrieve.py<br/>open one agreement,<br/>cut it into clauses,<br/>rank by keywords (BM25)<br/>and topic words"]
        JUDGE{"JUDGE<br/>does a passage<br/>settle it?"}
        MORE["LOOK AGAIN<br/>take all the other passages"]
        DRAFT["DRAFT<br/>write an answer<br/>and copy 1 to 3 quotes"]
        CHECK{"CHECK · src/verify.py<br/>is every quote<br/>in the file?"}
        FIT["SECOND READER<br/>off by default: do the<br/>quotes fit the question?"]
        YES(["ANSWER<br/>with the proven quotes"])
        NO(["DECLINE<br/>with the reason"])
        MASK -->|masked question| SEARCH
        SEARCH -->|best 10 passages| JUDGE
        SEARCH -->|no readable file| NO
        JUDGE -->|not yet| MORE
        MORE --> JUDGE
        JUDGE -->|no, all read| NO
        JUDGE -->|yes| DRAFT
        DRAFT --> CHECK
        CHECK -->|no, 1st try| DRAFT
        CHECK -->|no, 2nd try| NO
        CHECK -->|yes| YES
        CHECK -.->|if switched on| FIT
        FIT -.->|yes| YES
    end

    subgraph OUT["4 · The only door to the model"]
        MODEL["src/model.py<br/>ask_model"]
        LOG["src/llm_log.py<br/>logged_call"]
        LOGS[("logs/llm_calls.jsonl<br/>everything that was sent")]
        LLM[["HOSTED MODEL<br/>outside our code"]]
        MODEL --> LOG
        LOG --> LOGS
        LOG <--> LLM
    end

    THIN["src/thin.py<br/>baseline, no model"]
    SHOW(["Result on the page<br/>with the clause marked"])

    APP -->|key in .env| MASK
    APP -->|no key| THIN
    CLEAN --> SEARCH
    CLEAN --> THIN
    JUDGE <-.-> MODEL
    DRAFT <-.-> MODEL
    YES --> SHOW
    NO --> SHOW
    THIN --> SHOW

    classDef code fill:#e3f1e8,stroke:#2e7d51,color:#123524
    classDef ai fill:#e6e4fb,stroke:#5b4bc4,color:#1f1a52
    classDef safe fill:#fff1c9,stroke:#b07d00,color:#4a3500
    classDef store fill:#e8edf3,stroke:#5a6b7f,color:#1d2833
    classDef outside fill:#fbdcd6,stroke:#b8402a,color:#571a0e
    classDef ends fill:#ffffff,stroke:#333333,color:#111111
    class ING,REG,APP,SEARCH,MORE,THIN,MODEL,LOG code
    class JUDGE,DRAFT,FIT ai
    class MASK,CHECK safe
    class ZIP,CLEAN,LOGS store
    class LLM outside
    class WEB,YES,NO,SHOW ends
    classDef zone fill:#fafafa,stroke:#9aa3ad,color:#111111
    class PREP,ASK,FLOW,OUT zone
```

Green is plain code, yellow is a safety step in plain code, purple asks the model, grey is a stored file and red is outside our code. Dotted lines are calls to the model, or the optional second reader.

1. **Prepare.** One command repairs the agreements from the desk's zip and links each agreement number to its file.
2. **Ask and mask.** `app.py` takes the question, and `mask.py` hides personal data before anything is sent.
3. **Search.** `retrieve.py` opens one agreement and ranks its clauses by keywords, without a model.
4. **Judge and draft.** The model reads the best 10 passages, and the rest if none of them settles the question. Then it drafts an answer with quotes.
5. **Check.** `verify.py` looks for every quoted word, in order, in the agreement. After two failed tries the assistant declines.

## Where we stand

We ran the desk's sealed test once, on 1 January 2027: 100 questions, 60 with a clause and 40 without. **The flow meets every term except one: it gives a false clause too often.**

| System | Quotes found in the file<br/>(at least 98%) | Right clause<br/>(at least 36 of 60) | False clause<br/>(at most 6 of 40) | Register errors found<br/>(at least 10 of 14) | Personal data sent<br/>(none) |
|---|---|---|---|---|---|
| Thin pipeline | 93 of 98 (95% ± 2), not met | 9 of 60 (15% ± 5), not met | 38 of 40 (95% ± 3), not met | 12, with 3 false alarms, met | no model used |
| **Final flow** | **64 of 64, met** | **53 of 60 (88% ± 4), met** | **9 of 40 (23% ± 7), not met** | **12, with 3 false alarms, met** | **none in 200 calls, met** |

Compared with the thin pipeline, the flow finds six times as many right clauses and gives a quarter of the false ones. It is still 3 above the limit of 6. We did not change the code and run it again: a test you have already seen is no longer a test.

Our own test has 28 questions, each on a different agreement. Rishabh and Om labelled them alone and agreed on 22 of 28 (Cohen's kappa 0.57).

| System | Right clause | False clause |
|---|---|---|
| Thin pipeline, no language model | 3 of 18 | 10 of 10 |
| Flow | 17 of 18 | 0 of 10 |

Such a good score made us suspicious, because the questions are ours. So we also wrote 21 fresh questions after the search was finished. The thin pipeline found 1 of 15 clauses, and gave a false one 6 times out of 6. The flow found 14 of 15 and gave no false one. One caution: we added the second look after we saw where these clauses sat, so for that one change the fresh set was not unseen. The official test was, and there the flow gave 9 false clauses in 40, after none in our own 24 (18 drafts and 6 fresh ones).

**What we found after the official run.** Our questions were short and pointed. The desk's public samples are broad and take the clause for granted ("What restriction on competing or on dealing in competing products does the agreement place on a party?"). So we wrote 50 practice questions in that style, 36 without a clause, and the same kind of mistake appeared. We then added a second reader, which asks whether the quoted words answer the exact question.

| 50 practice questions in the desk's style | False clause | Right clause |
|---|---|---|
| Submitted flow | 5 of 36 (14% ± 6) | 11 of 14 |
| With the second reader | 1 of 36 (3% ± 3) | 11 of 14 |

It also kept all 47 right answers on our older questions. **The second reader has not taken the desk's official test, so the official result above stands and the submitted flow runs without it.** It is in the code behind `--second-reader`, for the improved version. Decision 12 has the details and the limits of this evidence.

Each step and its error bar is in [docs/EVAL_LOG.md](docs/EVAL_LOG.md).

## Where to find each requirement

The brief has eight requirements. Each row says what we built and where the proof is.

| | Requirement | What we have | Proof |
|---|---|---|---|
| R1 | A clean corpus, by script | 40 of 44 agreement files, rebuilt from the zip with one command | [src/ingest.py](src/ingest.py), [docs/DATA_AUDIT.md](docs/DATA_AUDIT.md) |
| R2 | The register checked against the agreements | 12 of the 14 wrong rows found, 3 false alarms | [src/register_check.py](src/register_check.py), [results/register_check.csv](results/register_check.csv) |
| R3 | A thin pipeline: question in, quoted clause out | Keyword search and the best sentence, with no model | [src/thin.py](src/thin.py), [src/retrieve.py](src/retrieve.py) |
| R4 | Our own golden set, labelled by two members | 28 questions on 28 agreements, 10 without a clause, kappa 0.57 | [golden/](golden/) |
| R5 | A baseline, then one measured change at a time | Each step with its error bar, and one official run | [docs/EVAL_LOG.md](docs/EVAL_LOG.md), [results/](results/) |
| R6 | A LangGraph flow that can decline | Two loops with a limit, and three reasons to say no | [src/flow.py](src/flow.py) |
| R7 | Every quote checked in code | Every quoted word, in order, in the file | [src/verify.py](src/verify.py) |
| R8 | Personal data masked before any model call | Nothing found in 200 logged calls | [src/mask.py](src/mask.py), [logs/](logs/), [docs/DATA_RULES.md](docs/DATA_RULES.md) |

## Run it

You need Python 3.12 or newer. The desk's zip is already in `handover/`.

```bash
git clone https://github.com/Pritam-chavhan/partner-desk-contract-assistant
cd partner-desk-contract-assistant
python3 -m venv .venv && . .venv/bin/activate     # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then fill in API_KEY and MODEL

python -m src.ingest               # rebuild the clean agreements from the zip
python -m src.register_check       # list register rows that contradict their agreement
python app.py                      # the demo page, at http://localhost:8000
python demo.py                     # the six demo steps in the terminal
python -m pytest -q                # the 36 tests, no key needed
```

Ask your own question:

```bash
python -m src.flow --agreement AGR-4169 --ask "What renewal term follows the first term?"
```

`app.py`, `demo.py` and the flow need a key. Any service that speaks the OpenAI format works. We used `gemini-3.5-flash-lite` from Google AI Studio. The ingest, the register check, the baseline and the tests need no key.

Check our numbers again, without a key:

```bash
sh run_golden.sh                                                        # the baseline on our own questions
python client/accept.py register --file results/register_check.csv      # the register check
python client/accept.py check --pred results/final/flow_v1.jsonl        # every official quote is in its file
python client/accept.py pii --log logs/llm_calls.jsonl                  # no personal data in the 200 calls
```

Please do not run `run_official.sh` again. Each system gets one official run, and `results/test_runs.log` holds ours.

## The chat

https://partner-desk-one.vercel.app runs the same flow as this repository.

- Name a contract, by company or number, and ask about one rule. It remembers the contract for the next question.
- It shows the clause in the contract's own words and marks it in the full text beside the chat. Or it says that it found none, and how much it read.
- It also asks the second reader. If that one disagrees, the answer carries a warning.
- All 147 questions of our own tests are there with their stored answers, mistakes included. They work even when the model does not.
- It answers about one contract at a time. It uses a free model with a daily limit, so a visitor can ask 12 questions in five minutes.

The same idea runs on your own computer with `python app.py` ([picture](docs/demo.png)).

## When a partner changes hands

```bash
python -m src.partner_sold Purolator
```

One page for the Head of the desk: what each side may do when control changes, whether the agreement can be assigned, and what was paid in FY 2025-26. It uses the second reader, because an invented clause is the worst mistake here.

- **The clauses.** Our own questions hold 13 on control and assignment. With the second reader, the flow gave no false clause in the 8 without one, and found 4 of the 5 clauses. We used some of these questions while we built it, so this is not a sealed result.
- **The payments.** They are added up in code, and no ledger row goes to the model. The ledger has 5 payments posted twice and 4 reversals, so a plain sum is wrong. A second script gave the same total for all 41 agreement numbers. Dollars and rupees stay apart.

## Our decisions

Each record holds the options, what we tested, what it cost and what would change our mind.

| No. | Question | We chose | Owner |
|---|---|---|---|
| [1](docs/decisions/01_files_left_out.md) | Which files stay out? | Four of 44: an empty file, a circular, a copy and an unsigned draft | Om |
| [2](docs/decisions/02_passages.md) | How do we cut an agreement? | At its clauses, and again after 220 words | Adwin |
| [3](docs/decisions/03_label_disagreements.md) | What if two labellers disagree? | They read the clause again. The first labels stay on record | Rishabh |
| [4](docs/decisions/04_masking.md) | What do we hide, and in what order? | E-mails, codes, long numbers, then names | Pritam |
| [5](docs/decisions/05_real_contradictions.md) | What is a real register error? | Turn both sides into one form first, then compare | Om |
| [6](docs/decisions/06_search_method.md) | Keyword search, dense search or both? | Keywords, with contract words for 21 topics | Adwin |
| [7](docs/decisions/07_size_of_change.md) | How big must a gain be? | More than one standard error, or free and useful for a later step | Rishabh |
| [8](docs/decisions/08_draft_check.md) | What checks a draft? | Plain code, every word in order, two tries | Pritam |
| [9](docs/decisions/09_trust_in_register.md) | How far do we trust the register? | It points to a file. The agreement is the proof | Om |
| [10](docs/decisions/10_how_many_passages.md) | How many passages does the model read? | Ten first, then all the rest before a no | Adwin |
| [11](docs/decisions/11_golden_questions.md) | What makes a fair golden set? | The desk's own words, many agreements, and a third with no clause | Rishabh |
| [12](docs/decisions/12_when_to_decline.md) | When do we say no? | No file, no clause after reading everything, or no proof | Pritam |
| [13](docs/decisions/13_fix_after_the_run.md) | A fix found after the official run? | Keep the tested flow. The fix waits, switched off | Pritam |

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
| `src/model.py`, `src/llm_log.py` | The one door to the model, and the log of every call | Pritam |
| `tests/` | 36 tests. They use made-up data and no key | All |
| `handover/`, `client/` | The desk's zip, and the desk's own checker | The desk |
| `results/`, `logs/` | Scores, the official run and the call log | Rishabh |
| `docs/decisions/` | Thirteen choices: the options, the evidence and the cost | All |
| `docs/contributions/` | One page for each member: pull requests, a decision, a mistake | All |
| `docs/EVAL_LOG.md`, `docs/DATA_AUDIT.md`, `docs/DATA_RULES.md` | Every score, every damaged file, and what may leave | Rishabh, Om, Pritam |
| `ai/` | Our notes on AI use, as the brief asks | All |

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

Agreement text is public, so it may be sent. Questions are masked first: names, phone numbers and account numbers are replaced. Register and ledger rows are never sent. Every call is logged, and the client's checker reads that log. The full rules are in [docs/DATA_RULES.md](docs/DATA_RULES.md).

## What we would not ship yet

- **Questions with no clause behind them.** Roughly one time in four, the flow then quotes a real clause that does not answer the question. The quote check cannot see this, because the words are in the file. Until it is fixed, a person must read the marked clause before anyone relies on it.
- **Wording outside our topic list.** Search knows how contracts phrase 21 topics. On 15 fresh questions the list did not help, and four clauses were outside the first ten passages. The second look is there for these.
- **Indirect questions.** Two of 49 clauses were missed with the text in front of the model. One question asked what a partner pays "if its deliveries keep failing", and the clause says "Monthly Performance Failures".
- **Two partners in one question.** The assistant answers for one agreement at a time.
- **Names in small letters.** "Ask Kiran" is hidden. "ask kiran" would pass.
- **Files we only have in part.** `doc_4857.txt` stops in mid-sentence. We say so when we find nothing in it.

## Credits

By Pritam Chavhan, Om Rohamare, Adwin Justa Manuel and Rishabh Kothari.

Agreement texts: CUAD v1, The Atticus Project, CC BY 4.0, cleaned by our script. Amul is named to make the case concrete. It did not supply this project or its data, and the desk, its people and every business figure are invented for teaching.
