# Data rules: what may leave our code

Owner: Pritam (Flow and Safety Owner). **Status: draft. The team agrees this file before the first model call.**

Counsel's rule: names, phone numbers and bank details of the desk's people and its partners' people do not go to any outside model.

| Class | Examples in this pack | Where it appears | What our code does | Where in code |
|---|---|---|---|---|
| Allowed | Text of the agreements, agreement numbers such as AGR-4169, our own prompts | `contracts/` | Sent as retrieved | `prompt()` in `src/flow.py` |
| Masked first | A question or a mail from the desk | `mail/`, question files | `mask()` replaces personal data with labels, then it is sent | `mask_step` in `src/flow.py` |
| Never sent | Names, phones, e-mails, account numbers, bank codes, payment references, keys. Register and ledger rows | `mail/`, `register/`, `finance/`, `.env` | The flow does not read register or ledger rows into a prompt. `names_from_handover()` reads names only to hide them | `src/mask.py` |

## How we detect it

In this order: e-mail and UPI addresses, bank codes, long numbers, names.

- **Long numbers.** Any run of 10 digits or more is hidden, with or without spaces and hyphens. We do not need to tell a phone from a payment reference, because neither may leave. An agreement number has four digits, so it stays.
- **Names.** We collect known names from the mails and the people columns of the hand-over, and hide the full name in any case. A first name or surname alone is hidden when it starts with a capital. Then we hide name-shaped text such as "Mr Shah" or "Kiran bhai".

**What it would miss**

- A new person who is not in the hand-over and has no title, for example "ask Kiran".
- A known first name written alone in small letters.
- A number shorter than 10 digits, such as a landline without its area code.
- An ordinary word that is also a known first name is hidden by mistake. This is the safe side to be wrong on.

## How we prove it

Every model call goes through `src/llm_log.py`. `python client/accept.py pii --log logs/llm_calls.jsonl` must pass on the log of our final runs.

Check made on 30 December 2026, before any model call, with the client's own checker on the text of the hand-over:

| Text checked | E-mails found | Numbers found | Names found |
|---|---|---|---|
| 8 mails, as they arrived | 7 | 11 | 7 |
| 8 mails, after `mask()` | 0 | 0 | 0 |
| Register and ledger, as they arrived | 4 | 348 | 4 |
| Register and ledger, after `mask()` | 0 | 0 | 0 |

A trial of 85 calls on 30 December also passed: 0 e-mails, 0 numbers, 0 names.

**The free service we tested with may use what it receives for training.** We send it only public agreement text and masked questions. For real desk agreements we would need signed terms, or a model on our own machines.

## Our own use of AI assistants

We do not paste these into a chat assistant: `.env`, anything from `register/`, `finance/` or `mail/`, and `client/frozen_test.jsonl`. They hold personal data, a secret, or the client's sealed test.
