"""The six steps of the live demo, in the order of the brief.

    python demo.py            all six, press Enter between them
    python demo.py 3          only step 3
    python demo.py 2 --agreement AGR-3503 --ask "Can we leave without giving a reason?"

Steps 2 and 3 use the full flow when .env holds a key, and the no-model pipeline when it does not.
The screen always says which one is answering.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

from src.ingest import open_pack, read_file
from src.retrieve import file_of
from src.thin import answer as thin_answer

ASK = {2: ("AGR-3503", "Can we walk away from the Purolator agreement without giving a reason?"),
       3: ("AGR-8255", "Does the mPhase agreement stop either side from selling competing products?")}


def title(text):
    print(f"\n{'=' * 78}\n{text}\n{'=' * 78}")


def run(*command):
    print("$ python " + " ".join(command))
    subprocess.run([sys.executable, *command], check=False)


def show_answer(agreement, question):
    load_dotenv()
    if (os.getenv("API_KEY") or os.getenv("OPENROUTER_API_KEY")) and os.getenv("MODEL"):
        from src.flow import HANDOVER, answer_question, build_flow
        from src.mask import names_from_handover
        from src.retrieve import search
        by = "the full flow"
        r = answer_question(build_flow(search, read_file, names_from_handover(HANDOVER)), "DEMO", question, agreement)
    else:
        by = "the no-model pipeline (no key in .env)"
        r = thin_answer(question, file_of(agreement), "clause", True, True)
    print(f"Agreement : {agreement}\nQuestion  : {question}\nAnswered by {by}\n")
    print(f"{r['route'].upper()}: {r['answer']}")
    for c in r["citations"]:
        text = " ".join(read_file(c["file"]).split())
        at = text.find(c["quote"])
        print(f"\nQuote, from {c['file']}:\n  \"{c['quote']}\"")
        if at >= 0:
            print(f"\nThe same place in the file:\n  ...{text[max(0, at - 120):at]}>>>{c['quote']}<<<"
                  f"{text[at + len(c['quote']):at + len(c['quote']) + 80]}...")


def rebuild(_):
    title("1. Rebuild the corpus from the zip")
    run("-m", "src.ingest")
    raw = open_pack()["doc_7140.txt"].decode("utf-8", "replace")
    at = raw.find("Agre-")
    print(f"\ndoc_7140.txt before: {raw[at - 30:at + 25]!r}")
    clean = read_file("doc_7140.txt")
    at = clean.find("Agreement (") if "Agreement (" in clean else clean.find("Reseller Agree")
    print(f"doc_7140.txt after : {clean[max(0, at - 20):at + 35]!r}")


def quote(a):
    title("2. Answer with a quote, and find it in the file")
    show_answer(a.agreement or ASK[2][0], a.ask or ASK[2][1])


def decline(a):
    title("3. Decline when the agreement is silent")
    show_answer(a.agreement or ASK[3][0], a.ask or ASK[3][1])


def changes(_):
    title("4. What each change did, on our golden set")
    print(f"{'system':14}{'right clause':>16}{'false clause':>16}{'quotes found':>16}")
    names = ["thin", "thin_clause", "thin_topics", "thin_gate", "flow_v1"]
    for name in names:
        path = Path(f"results/golden/{name}.json")
        if path.exists():
            m = json.loads(path.read_text())
            cells = [f"{m['right_clause']} of {m['with_clause']}", f"{m['false_clause']} of {m['without_clause']}",
                     f"{m['grounded']} of {m['answered']}"]
            print(f"{name:14}" + "".join(f"{c:>16}" for c in cells))
        else:
            print(f"{name:14}{'not run yet':>16}")
    print("\nFull table with error bars: docs/EVAL_LOG.md")


def register(_):
    title("5. A register row that is wrong, and the personal-data check")
    path = Path("results/register_check.csv")
    if path.exists():
        rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["field"] == "law"]
        for r in rows[:1]:
            print(f"{r['agreement_id']}: the register says {r['register_value']!r}, the agreement says {r['contract_value']!r}\n")
    run("client/accept.py", "pii", "--log", "logs/llm_calls.jsonl")


def official(_):
    title("6. The official run against the desk's terms")
    files = sorted(Path("results/final").glob("*.json"))
    if not files:
        print("No official run yet. It is made once, at the freeze.")
    for path in files:
        m = json.loads(path.read_text())
        print(f"\n{path.stem}  (commit {m.get('commit')})")
        for term, ok in m["terms"].items():
            print(f"  {'PASS' if ok else 'FAIL'}  {term}")


STEPS = {1: rebuild, 2: quote, 3: decline, 4: changes, 5: register, 6: official}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Live demo in six steps.")
    p.add_argument("step", nargs="?", type=int, choices=STEPS)
    p.add_argument("--agreement")
    p.add_argument("--ask")
    a = p.parse_args()
    for n in [a.step] if a.step else STEPS:
        STEPS[n](a)
        if not a.step and n < 6:
            input("\nPress Enter for the next step ")
