"""Decision 12, version 2: does a second reader stop clauses that do not answer the question?

    python golden/try_second_reader.py

1. Version 1 answers the trap questions: no clause, but a clause nearby that looks right.
2. The second reader then reads the quotes of every answer version 1 gave, on the traps and on our older
   questions. That shows what it stops and what it breaks. The desk's sealed test is not used.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.flow import FIT, answer_question, ready_flow          # noqa: E402
from src.mask import mask, names_from_handover, words_of_agreements   # noqa: E402
from src.ingest import HANDOVER                                # noqa: E402
from src.model import ask_model, read_json                     # noqa: E402

OUT = ROOT / "results/golden/second_reader.jsonl"
OLD = {"draft": ("golden/questions_draft.json", "results/trial/questions_draft_flow_v2.jsonl"),
       "fresh": ("golden/fresh_questions.json", "results/trial/fresh_questions_flow_v2.jsonl")}


def main():
    number = {f: a for a, f in json.loads((ROOT / "data/clean/agreements.json").read_text()).items() if f}
    names, known = names_from_handover(HANDOVER), words_of_agreements()
    rows, flow = [], ready_flow()
    for q in json.loads((ROOT / "golden/trap_questions.json").read_text(encoding="utf-8")):
        r = answer_question(flow, q["qid"], q["question"], number[q["file"]])
        rows.append({"group": "traps, " + q["set"], "question": q["question"], "expect": "decline", **r})
        print(q["qid"], "version 1:", r["route"], flush=True)
    for group, (questions, answers) in OLD.items():
        by_id = {q["qid"]: q for q in json.loads((ROOT / questions).read_text(encoding="utf-8"))}
        for line in (ROOT / answers).read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            rows.append({"group": group, "question": by_id[r["qid"]]["question"], "expect": by_id[r["qid"]]["expect"], **r})
    for r in rows:
        r["version_2"] = r["route"]
        if r["route"] == "answer":
            text = f"Question: {mask(r['question'], names, known)}\n\nQuotes:\n- " + "\n- ".join(c["quote"] for c in r["citations"])
            verdict = read_json(ask_model("second_reader", FIT, text))
            r["reader"], r["version_2"] = verdict, "answer" if verdict.get("answers") is True else "decline"
            print(r["qid"], "second reader:", r["version_2"], flush=True)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

    print(f"\n{'group':18}{'no clause: false ones, version 1 and 2':>42}{'with a clause: answered, 1 and 2':>38}")
    for group in dict.fromkeys(r["group"] for r in rows):
        no = [r for r in rows if r["group"] == group and r["expect"] == "decline"]
        yes = [r for r in rows if r["group"] == group and r["expect"] == "answer"]
        count = lambda part, key: sum(r[key] == "answer" for r in part)
        left = f"{count(no, 'route')} and {count(no, 'version_2')} of {len(no)}"
        right = f"{count(yes, 'route')} and {count(yes, 'version_2')} of {len(yes)}" if yes else "-"
        print(f"{group:18}{left:>42}{right:>38}")
    print(f"\nWritten to {OUT}")


if __name__ == "__main__":
    main()
