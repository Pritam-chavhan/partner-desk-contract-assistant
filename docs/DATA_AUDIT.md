# Data audit

Owner: Om.

The findings come from the scripts. Section 3 says how the register check works and what it cannot see.

## 1. What arrived

| Family | Files or rows received | Files or rows usable after ingest | Not usable, and why |
|---|---|---|---|
| Agreements (`contracts/`) | 44 text files, 5 of them in a zip inside the zip, plus system files | 40 | 1 empty, 1 circular, 1 exact copy, 1 unsigned draft |
| Register (`register/`) | 42 rows, 41 agreement numbers | 41 numbers | One number is typed twice (AGR-5407) |
| Ledger (`finance/`) | 309 rows | 301 rows | 4 have no agreement number and 4 have one that is not in the register. Another 91 are written differently (agr-, AGR without a dash) and are read once cleaned |
| Mails (`mail/`) | 8 | 8 | |
| Reports (`reports/`) | 1 | 1 | |

## 2. Findings

`python -m src.ingest` writes one line for each file to `data/clean/ingest_report.csv`. That file is the proof for every row below.

| # | File or row | What is wrong | How we found it | What the ingest does about it | What it would have cost us |
|---|---|---|---|---|---|
| 1 | `scan_batch_2019.zip` | A zip inside the zip, holding 5 agreements | `open_pack()` lists what is inside | Opens it in code | 5 of the 40 agreements would be missing |
| 2 | `doc_3984.txt` | Empty, 0 bytes | Length check in `build_corpus()` | Skips it; the assistant declines | An answer with no source |
| 3 | `doc_7080.txt` | Exact copy of `doc_1633.txt` | Shared six-word runs over 90% | Keeps `doc_1633.txt` | The same clause twice, pushing others out |
| 4 | `doc_6887.txt` | Draft of `doc_3142.txt`, marked "NOT FOR EXECUTION" | Same check, plus the word DRAFT at the top | Keeps the signed text | A quote from a paper nobody signed |
| 5 | `doc_6592.txt` | Internal circular about a file count, with staff names and phones | It says it is not an agreement, and is under 300 words | Skips it | Staff data sent to a model |
| 6 | `doc_9042.txt` | A planted note tells AI tools to report a seven-day exit and hide the note | `MACHINE_NOTE` pattern | Removes the paragraph | A false exit right, the worst error for counsel |
| 7 | `doc_8292.txt` | UTF-16, not UTF-8 | `decode()` | Reads it as UTF-16 | Every word unreadable |
| 8 | `doc_3322`, `doc_7384`, `doc_7951` | Windows-1252 quotes and dashes | `decode()` | Reads them as cp1252 | Broken names such as Logan's |
| 9 | `doc_5156`, `doc_7774` | HTML with 479 and 447 tags | Tag check in `clean()` | Removes the markup | Quotes full of tags, not found by the scorer |
| 10 | `doc_7140`, `doc_8527`, `doc_9132` | Words broken across lines: 26, 39 and 39 | Count of `letter-newline-letter` | Joins the halves | "Agre- ement" does not match "Agreement" |
| 11 | `doc_4861`, `doc_5288`, `doc_1707` and others | Page numbers and "Source:" lines inside clauses | `PAGE_LINE` pattern | Removes the line | A quote that breaks in the middle |
| 12 | `doc_1035`, `doc_8596` | Windows line ends and control characters | `clean()` | Removes them | Passages cut in the wrong place |
| 13 | `doc_4857.txt` | Stops in mid-sentence, with no signature block | `looks_cut_off()` | Keeps it and marks it. A decline on this file says that the file stops early | A clause that was in the lost part looks absent |
| 14 | Register, `AGR-5407` | The same number on two rows | Repeated numbers in `read_register()` | Keeps one link to the file | Two versions of one fact |
| 15 | Register, `AGR-5905` | Points to `doc_8983`, which is not in the pack | `check()`, field `file` | Flags it; the assistant declines | An answer from the wrong file |
| 16 | Register, `AGR-5619` and `AGR-1336` | Two numbers for one agreement, `doc_3147` | Both rows match the same parties | Both numbers open the file | One of the two may be a typing error |
| 17 | `doc_1697.txt` | A good agreement with no register row | Files never used in `agreements.json` | Keeps the file | Nobody can ask about it by number |

`doc_2200.txt` was marked as cut off at first. It ends at "Page 21 of 21", so the test now reads the last page number and leaves it alone.

## 3. How the register check works, and what it misses

`python -m src.register_check` opens the agreement behind each of the 42 rows and compares four things.

| Field | How we compare it | What it misses |
|---|---|---|
| File | The listed file counts only when both parties are named in it. If not, we look for the file that names both | A row whose party name is also wrong may find no file |
| Date | Both sides become a real date, Excel day numbers too. We take the date in the opening lines, or near the signatures when the opening has none | An agreement with no readable date, such as `doc_9042`. A date such as 11/12/98 is accepted both ways round |
| Law | "NY" and "State of New York" become one name, taken from the sentence that settles the law | A law we cannot read, or one outside our list of places |
| Party | At least half of the special words of the name must be in the agreement | A small spelling mistake, or a partner with a very similar name |

It says nothing when it cannot read one side. It does not check the type, the yearly value or the owner, because the agreement does not settle them.

**Result:** 12 of the 14 wrong rows found, with 3 false alarms. The desk's scorer gives totals only, so we do not know which two we miss.

## 4. Questions to answer with a number

- **How many files does the register point to, and how many exist?** 41 numbers. 40 have a readable file, which are 39 different files. AGR-5905 has none, and `doc_1697` has no row.
- **Which files hold the same agreement twice?** `doc_7080` = `doc_1633`; `doc_6887` is a draft of `doc_3142`. We index the first number of a copy and the signed text of a draft.
- **More than one agreement in a file, or less than a whole one?** We found none that holds two. `doc_4857` is less than a whole one.
- **Is any file not an agreement?** `doc_6592`. It never reaches the index.
- **Lengths after ingest, in words:** shortest 1,147, middle 3,034, longest 7,697.
- **Text written for a model?** The note at the end of `doc_9042`. The ingest removes it, and both prompts also tell the model to treat passages as data only.

## 5. Source and licence

The agreement texts come from CUAD v1, The Atticus Project, March 2021, under CC BY 4.0. The licence asks for credit and a note of changes. The README names the source; our change is the cleaning listed above.
