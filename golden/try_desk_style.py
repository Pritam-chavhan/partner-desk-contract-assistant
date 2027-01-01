"""Decision 12: the same assistant on questions worded the way the desk words them.

    python golden/try_desk_style.py

The desk's public samples (client/sample_questions.jsonl) are broad and take the clause for granted: "What
restriction on competing or on dealing in competing products does the agreement place on a party?" Ours were
short and pointed. These 50 follow the desk's style: 36 have no clause, 14 have one. The sealed test is not used.

Answers are saved one by one, so a run that stops can be started again and goes on where it was.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.flow import FIT, HANDOVER, answer_question, build_flow      # noqa: E402
from src.ingest import is_cut_off, read_file                          # noqa: E402
from src.mask import mask, names_from_handover, words_of_agreements   # noqa: E402
from src.model import ask_model, read_json                            # noqa: E402
from src.retrieve import search                                       # noqa: E402

QUESTIONS = ROOT / "golden/desk_style_questions.json"
OUT = ROOT / "results/golden/desk_style.jsonl"


def plain(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def on_the_clause(row, q):
    """An answer to a question with a clause is right when a quote holds the marked words, or part of them."""
    marks = [plain(e) for e in q["evidence"]]
    quotes = [plain(c["quote"]) for c in row["citations"]]
    return any(m in quote or quote in m for m in marks for quote in quotes)


def main():
    questions = {q["qid"]: q for q in json.loads(QUESTIONS.read_text(encoding="utf-8"))}
    rows = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines()] if OUT.exists() else []
    done = {r["qid"] for r in rows}
    names, known, trace = names_from_handover(HANDOVER), words_of_agreements(), []

    def ask(purpose, instructions, content):
        reply = ask_model(purpose, instructions, content)
        trace.append({"step": purpose, "reply": read_json(reply)})
        return reply

    flow = build_flow(search, read_file, names, ask, known, is_cut_off)
    for q in questions.values():
        if q["qid"] in done:
            continue
        trace.clear()
        agreement = re.search(r"AGR-\d{4}", q["question"]).group()
        r = answer_question(flow, q["qid"], q["question"], agreement)
        r["with_second_reader"] = r["route"]
        if r["route"] == "answer":
            text = (f"Question: {mask(q['question'], names, known)}\n\nQuotes:\n- "
                    + "\n- ".join(c["quote"] for c in r["citations"]))
            verdict = read_json(ask("second_reader", FIT, text))
            r["with_second_reader"] = "answer" if verdict.get("answers") is True else "decline"
        r["trace"] = list(trace)
        rows.append(r)
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(q["qid"], q["topic"], "expected:", q["expect"], "| version 1:", r["route"],
              "| second reader:", r["with_second_reader"], flush=True)

    print()
    for part in ("practice", "check"):
        no = [r for r in rows if questions[r["qid"]]["set"] == part and questions[r["qid"]]["expect"] == "decline"]
        yes = [r for r in rows if questions[r["qid"]]["set"] == part and questions[r["qid"]]["expect"] == "answer"]
        for key, name in (("route", "version 1"), ("with_second_reader", "with second reader")):
            false = sum(r[key] == "answer" for r in no)
            right = sum(r[key] == "answer" and on_the_clause(r, questions[r["qid"]]) for r in yes)
            print(f"{part:9}{name:20} false clause {false:2} of {len(no)}   right clause {right:2} of {len(yes)}")
    print(f"\nWritten to {OUT}")


if __name__ == "__main__":
    main()
