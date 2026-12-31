"""R3: the thin pipeline. It uses no language model: search, then quote the best sentence.

    python -m src.thin --questions golden/golden_set.jsonl --out results/golden/thin.jsonl

It is our baseline. Each switch turns on one change, so we can measure one thing at a time:
    --cut clause   cut the agreement at its clauses instead of every 150 words
    --topics       also look for the words a contract uses for the topic
    --gate         decline when no sentence uses the contract's words for the topic
"""
import argparse
import json
import re
from pathlib import Path

from src.ingest import read_file
from src.retrieve import TOPICS, bm25, file_of, rank, topics_of
from src.verify import find_quote

SENTENCE_END = re.compile(r"(?<=[a-z)\"”][.;])\s+(?=[A-Z(\"“\d])")
NO_CLAUSE = "I found no clause on this point."


def sentences(passage):
    return [s for s in SENTENCE_END.split(passage) if len(s.split()) >= 6]


def fit(sentence):
    """A quote may hold at most 120 words."""
    return " ".join(sentence.split()[:110])


def best_sentence(question, passages, use_topics, gate):
    """The sentence that shares most with the question, looking at the best passages first."""
    options = [(n, s) for n, p in enumerate(passages) for s in sentences(p)]
    if not options:
        return None
    scores = bm25(question, [s for _, s in options])
    names = topics_of(question)
    top = max(scores) or 1.0
    marked = []
    for (n, s), score in zip(options, scores):
        on_topic = any(re.search(TOPICS[name][1], s, re.I) for name in names)
        if gate and names and not on_topic:
            continue
        marked.append((score / top + (1.0 if use_topics and on_topic else 0) - 0.15 * n, s))
    return max(marked)[1] if marked else None


def answer(question, file, cut="words", topics=False, gate=False):
    text = read_file(file)
    passages = [p for _, p in rank(question, text, cut, topics)] if text else []
    sentence = best_sentence(question, passages, topics, gate)
    quote = find_quote(fit(sentence), text) if sentence else None
    if not quote:
        return {"route": "decline", "answer": NO_CLAUSE if text else
                "I have no readable file for this agreement.", "citations": []}
    return {"route": "answer", "answer": "The agreement says: " + quote,
            "citations": [{"file": file, "quote": quote}]}


def main():
    p = argparse.ArgumentParser(description="Baseline without a language model.")
    p.add_argument("--questions", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--cut", choices=["words", "clause"], default="words")
    p.add_argument("--topics", action="store_true")
    p.add_argument("--gate", action="store_true")
    a = p.parse_args()
    rows = [json.loads(x) for x in Path(a.questions).read_text(encoding="utf-8").splitlines() if x.strip()]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            result = answer(r["question"], file_of(r["agreement_id"]), a.cut, a.topics, a.gate)
            f.write(json.dumps({"qid": r["qid"], **result}, ensure_ascii=False) + "\n")
    print(f"{len(rows)} questions answered in {out}")


if __name__ == "__main__":
    main()
