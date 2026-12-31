"""R4: turn two people's separate labels into golden/golden_set.jsonl.

1. python golden/build_golden.py pages      writes data/clean/label_<name>.html for each labeller
2. Each labeller opens their own page, reads the agreement and picks answer or decline, alone,
   without looking at the other's labels or at questions_draft.json. "Save my labels" downloads
   labels_<name>.csv, which goes into golden/.
3. python golden/build_golden.py join       compares the two files and writes the golden set

Where the two labels differ, read the agreement together and write the final label in
golden/settled.csv (qid,expect,why). Then run "join" again. The first labels are never changed.
If both missed a clause, settled.csv can correct that too.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
LABELLERS = ("rishabh", "om")


def read_csv(path):
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {r["qid"]: r for r in csv.DictReader(f)}


def questions():
    """The draft questions, with the agreement number looked up from the file name."""
    from src.ingest import CLEAN

    links = json.loads((CLEAN / "agreements.json").read_text(encoding="utf-8"))
    number = {file: agreement for agreement, file in links.items() if file}
    rows = json.loads((HERE / "questions_draft.json").read_text(encoding="utf-8"))
    for r in rows:
        r["agreement_id"] = number.get(r["file"], "")
        if not r["agreement_id"]:
            print(f"{r['qid']}: no agreement number points to {r['file']}. Check agreements.json.")
    return rows


def pages():
    """One page per labeller, with the questions and the agreements but not the expected answers."""
    from src.ingest import read_file

    # The 28 most useful questions come first; the others are optional and make the error bar smaller.
    rows = sorted(questions(), key=lambda r: not r["first"])
    data = {"needed": sum(r["first"] for r in rows)}
    data |= {"questions": [{k: r[k] for k in ("qid", "agreement_id", "file", "question")} for r in rows],
            "texts": {r["file"]: read_file(r["file"]) for r in rows}}
    page = (HERE / "label_page.html").read_text(encoding="utf-8")
    for who in LABELLERS:
        path = HERE.parent / "data" / "clean" / f"label_{who}.html"
        inside = json.dumps({"who": who, **data}, ensure_ascii=False).replace("<", "\\u003c")
        path.write_text(page.replace("/*DATA*/null", inside), encoding="utf-8")
        print(f"wrote {path}")


def join():
    one, two = (read_csv(HERE / f"labels_{who}.csv") for who in LABELLERS)
    settled = read_csv(HERE / "settled.csv")
    out, todo, skipped = [], [], 0
    for r in questions():
        a, b = (s.get(r["qid"], {}).get("label", "").strip().lower() for s in (one, two))
        if a not in ("answer", "decline") or b not in ("answer", "decline"):
            skipped += 1            # not labelled by both, so it cannot be in the golden set
            continue
        final = settled.get(r["qid"], {}).get("expect", "").strip().lower() or (a if a == b else "")
        if final not in ("answer", "decline"):
            todo.append(f"{r['qid']}: {LABELLERS[0]} says {a}, {LABELLERS[1]} says {b}. Settle it in settled.csv")
            continue
        if final == "answer" and not r["evidence"]:
            todo.append(f"{r['qid']}: you agreed there is a clause. Copy it into \"evidence\" in questions_draft.json")
            continue
        found = final == "answer"
        out.append({"qid": r["qid"], "agreement_id": r["agreement_id"], "question": r["question"],
                    "labeller_1": a, "labeller_2": b, "expect": final,
                    "file": r["file"] if found else "", "evidence": r["evidence"] if found else []})
    if todo:
        sys.exit("\n".join(todo))
    declines = sum(r["expect"] == "decline" for r in out)
    if len(out) < 24 or declines < 8:
        sys.exit(f"Only {len(out)} questions, {declines} without a clause. The course asks for 24 and 8.")
    path = HERE / "golden_set.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    print(f"{len(out)} questions written to {path.name} ({declines} without a clause, {skipped} not labelled by both). Now run: python client/accept.py agree --file golden/golden_set.jsonl")


if __name__ == "__main__":
    {"pages": pages, "join": join}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
