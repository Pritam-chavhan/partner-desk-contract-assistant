"""R3, decision 6: keywords, topic words, dense search, or two of them joined?

    pip install fastembed
    python -m src.compare_search golden/questions_draft.json golden/fresh_questions.json

For each question with a clause we ask one thing: at which place does each search put the passage
that holds it? The dense model (bge-small, 130 MB) runs on this laptop, so no text goes to a service.
Without fastembed the script still compares the two keyword searches.
"""
import csv
import json
import math
import sys
from pathlib import Path

from src.ingest import read_file
from src.llm_log import logged_call
from src.mask import mask, words_of_agreements
from src.retrieve import cut_by_clause, rank
from src.verify import find_quote

MODEL = "BAAI/bge-small-en-v1.5"
RRF = 60          # the usual constant: it stops one first place from deciding everything
OUT = Path("results/golden/search_compare.csv")


def load_model():
    try:
        from fastembed import TextEmbedding
    except ImportError:
        print("fastembed is not installed, so dense search is left out.")
        return None
    return TextEmbedding(MODEL)


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1)


def dense_order(question, passages, vectors, model):
    """Passages ordered by meaning: the closer two vectors point, the closer the texts."""
    q = logged_call("embed_question", lambda text: list(model.query_embed(text)), text=question)[0]
    q = [float(x) for x in q]
    return sorted(passages, key=lambda p: -cosine(q, vectors[p]))


def join(*orders):
    """Reciprocal rank fusion: a passage earns 1 / (60 + its place) from each list."""
    points = {}
    for order in orders:
        for place, p in enumerate(order, 1):
            points[p] = points.get(p, 0) + 1 / (RRF + place)
    return sorted(points, key=lambda p: -points[p])


def place_of(evidence, order):
    """The place of the first passage that holds the start of a right clause. 0 means not found."""
    starts = [" ".join(e.split()[:9]) for e in evidence]
    return next((n for n, p in enumerate(order, 1) if any(find_quote(s, p) for s in starts)), 0)


def read_questions(path):
    """The questions that have a clause, from a .json list or a .jsonl file."""
    text = Path(path).read_text(encoding="utf-8")
    rows = [json.loads(x) for x in text.splitlines() if x.strip()] if path.endswith(".jsonl") else json.loads(text)
    return [r for r in rows if r["expect"] == "answer"]


def compare(rows, model):
    """Return {search: [place for each question]}."""
    places, vectors, known = {}, {}, words_of_agreements()
    for r in rows:
        text = read_file(r["file"])
        question = mask(r["question"], (), known)
        passages = list(dict.fromkeys(cut_by_clause(text)))
        orders = {"keywords": [p for _, p in rank(question, text, topics=False, k=None)],
                  "keywords + topics": [p for _, p in rank(question, text, k=None)]}
        if model:
            new = [p for p in passages if p not in vectors]
            if new:
                found = logged_call("embed_passages", lambda texts: list(model.passage_embed(texts)), texts=new)
                vectors.update((p, [float(x) for x in v]) for p, v in zip(new, found))
            orders["dense"] = dense_order(question, passages, vectors, model)
            orders["keywords + dense"] = join(orders["keywords"], orders["dense"])
            orders["keywords + topics + dense"] = join(orders["keywords + topics"], orders["dense"])
        for name, order in orders.items():
            places.setdefault(name, []).append(place_of(r["evidence"], order))
    return places


def main():
    model, table = load_model(), []
    for path in sys.argv[1:]:
        rows = read_questions(path)
        print(f"\n{Path(path).name}: {len(rows)} questions with a clause")
        print(f"{'search':28}{'first':>7}{'top 3':>7}{'top 6':>7}{'top 10':>8}")
        for name, places in compare(rows, model).items():
            hits = [sum(0 < p <= k for p in places) for k in (1, 3, 6, 10)]
            print(f"{name:28}{hits[0]:7}{hits[1]:7}{hits[2]:7}{hits[3]:8}")
            table.append([Path(path).name, len(rows), name, *hits, " ".join(map(str, places))])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["questions", "n", "search", "first", "top3", "top6", "top10", "place_of_each"])
        w.writerows(table)
    print(f"\nWritten to {OUT}")


if __name__ == "__main__":
    main()
