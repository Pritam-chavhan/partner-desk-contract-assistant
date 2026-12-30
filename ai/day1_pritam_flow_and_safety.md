# Flow, quote check and masking

1. **Who, tool, purpose.** Pritam, with Claude (Opus 5.6). To set up the repository, propose the roles and write the first version of the Flow and Safety code.
2. **Prompts, in short.** "Access the IITGN mail and the top 2 mails, I want to create a project on that." Then: assign the roles, set up the repo, start the project in a way the whole team can understand, and list what each teammate must do.
3. **Answer, in summary.** Claude read the brief and the starter files. It wrote `src/mask.py`, `src/verify.py`, `src/model.py`, `src/flow.py`, the tests, `docs/TEAM_PLAN.md`, a draft of `docs/DATA_RULES.md` and the flow diagram in the README.
4. **Used, rejected, and why.** TO FILL by Pritam after reading the code.
5. **Verified, and how.** 8 tests with a scripted model. Masking checked on Pritam's Mac with `accept.py pii`: only counts were shown to the assistant. The three sample clauses were found by the quote check. Not yet run with a real model.

The assistant was not shown the contents of the register, the ledger, the mails or the frozen test.

**Later the same evening.** Claude also wrote first versions of the other three parts. They are not in this branch: each teammate gets their own files, checks them and commits them. While reading the contracts folder, the assistant opened the staff circular `doc_6592.txt`, which holds invented names and phone numbers. It should have been left out like the mails. Nothing from it is in our files.
