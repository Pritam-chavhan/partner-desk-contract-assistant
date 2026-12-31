"""R3: find the passages of one agreement that may answer a question.

We never search all the agreements at once. The agreement number tells us which file to open,
and only that file is searched. So a clause from another partner's agreement cannot be quoted.
"""
import json
import math
import re
from collections import Counter

from src.ingest import CLEAN, read_file

K = 6                 # passages the baseline looks at
WINDOW = 150          # words in a passage when we cut by length
LONGEST = 220         # a clause longer than this is cut again

STOP = set("""a an and any are as at be by can could do does for from has have how i if in into is it its
 may much must of on or our shall should that the their them there this to under us was we what when which who
 will with without would you your agreement agreements party parties between please tell me agr""".split())

# How the desk says it -> how a contract says it. Each topic: (words in the question, words in the clause).
TOPICS = {
    "renewal": (r"renew|roll(?:ing|s)? over|extend|another (?:year|term)|carry on|next term",
                r"renew\w*|extend\w* (?:the|this) (?:term|agreement)|successive"),
    "exit": (r"without (?:a |any |giving a )?(?:cause|reason)|no reason|walk away|get out|leave early|for convenience|end it any ?time|just (?:end|stop|leave)",
             r"without cause|for (?:any|no) reason|for convenience|non-cause|at any time (?:upon|by|with)|may terminate this agreement (?:upon|by|with)"),
    "law": (r"\blaws?\b|jurisdiction|which state",
            r"govern\w* (?:by|and|under)|laws? of|construed"),
    "exclusive": (r"exclusiv|only (?:seller|distributor|partner)|sole\b|someone else in",
                  r"exclusiv\w*|sole and|non-exclusive"),
    "minimum": (r"minimum|at least how much|must (?:we|they|\w+) (?:buy|order|purchase)|commitment",
                r"minimum|not less than|at least"),
    "cap": (r"\bcap\b|liabil|maximum (?:damages|we can claim)|most (?:we|they) (?:can|would) (?:pay|claim|owe)",
            r"liability[^.]{0,220}(?:exceed|limited to|limited)|(?:exceed|limited to)[^.]{0,120}liab|liable for (?:more|any)"),
    "control": (r"change (?:of|in) control|bought|acquir|taken over|takeover|sold to|new owner|changes hands|merge",
                r"change (?:of|in) control|merge\w*|acqui\w*|substantially all"),
    "assign": (r"assign|transfer (?:the|this|it)|hand (?:it|the agreement) over",
               r"assign\w*|transfer\w* (?:its|this|the|any)"),
    "audit": (r"audit|inspect|check (?:their|the|its) (?:books|records|accounts)|books",
              r"audit\w*|inspect\w*|books (?:and|of) (?:records|account)"),
    "insurance": (r"insur|\bcover(?:age)?\b",
                  r"insurance|insured"),
    "compete": (r"compet|rival",
                r"compet(?:e|es|ing|itive|itor|itors)\b(?! (?:court|jurisdiction))|not (?:sell|market|distribute|represent)"),
    "warranty": (r"warrant|guarantee|defect|faulty|broken|how long are we covered",
                 r"warrant\w*|guarantee\w*|defect\w*"),
    "ownership": (r"\bowns?\b|ownership|belongs? to|patent|copyright|trade ?marks?|logo|keeps? the (?:content|rights|design)",
                  r"ownership|title and interest|intellectual property|trade ?marks?|patents?|copyrights?|proprietary"),
    "staff": (r"hire|recruit|poach|staff|employees?|people who (?:just )?left",
              r"employ (?:employees|any)|solicit\w*|hire\w*|employees of the other"),
    "dispute": (r"dispute|arbitrat|\bcourt\b|sue\b|fight|fall out|disagree",
                r"arbitrat\w*|dispute\w*|jurisdiction|mediat\w*"),
    "price": (r"price|raise|increase|discount|cheaper", r"price\w*|increase\w*|discount\w*|price list"),
    "payment": (r"\bpay(?:s|ment|ments|ing)?\b|paid|invoice|late fee|overdue|share of|\bcut\b|royalt|commission|percent",
                r"late (?:fee|charge)|overdue|per month|invoice\w*|royalt\w*|commission\w*|\d ?%|percent"),
    "penalty": (r"penalt|fine\b|keeps? failing|poor (?:service|performance)|fails? again",
                r"penalt\w*|liquidated damages|performance failure\w*|service credit\w*"),
    "end date": (r"when does .* (?:end|expire|finish|run out)|how long (?:does|will|is)|expir|end date|still (?:valid|running)",
                 r"term of this agreement|initial term|expire\w*|shall continue|remain in (?:force|effect)"),
    "after the end": (r"after (?:it|the agreement|termination) (?:ends?|is over)|left[- ]?over|remaining stock|unsold",
                      r"upon (?:expiration|termination)|after (?:expiration|termination)|effects? of termination|surviv\w*"),
    "licence": (r"licen[cs]e|allowed to use|may (?:we|they) use", r"licen[cs]e\w*|right to use"),
}


def topics_of(question):
    return [name for name, (ask, _) in TOPICS.items() if re.search(ask, question, re.I)]


def words(text):
    """Lower-case words without endings such as -s and -ed, so "renewed" meets "renews"."""
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w not in STOP:
            out.append(re.sub(r"(?<=\w{4})(?:ation|ing|ies|ed|es|al|s)$", "", w))
    return out


# ---------------------------------------------------------------- cutting an agreement into passages
def cut_by_length(text, size=WINDOW):
    parts = text.split()
    return [" ".join(parts[i:i + size]) for i in range(0, len(parts), size)]


CLAUSE_START = re.compile(
    r"(?:(?<=\n)|(?<=[.;:] )|^)(?=(?:ARTICLE\s+[IVX\d]+|Article \d+|Section \d+|SECTION \d+|\d{1,2}\.\d{0,2}\.?\s+[A-Z\"“]|\d{1,2}[.)]\s+[A-Z\"“]|[A-Z]\.\s+[A-Z]{2,}))")


def cut_by_clause(text):
    """Cut where a numbered clause starts. Tiny pieces join the next one; long ones are cut by length."""
    out, held = [], ""
    for piece in CLAUSE_START.split(text):
        held = f"{held} {' '.join(piece.split())}".strip()
        if len(held.split()) >= 25:
            out += cut_by_length(held, LONGEST)
            held = ""
    return out + ([held] if held else [])


# ---------------------------------------------------------------- BM25 keyword search
def bm25(query, passages, k1=1.2, b=0.75):
    """Score each passage. Rare words count more; repeats and long passages count less."""
    docs = [Counter(words(p)) for p in passages]
    lengths = [sum(d.values()) or 1 for d in docs]
    average = sum(lengths) / len(lengths) if docs else 1
    scores = [0.0] * len(docs)
    for word in set(words(query)):
        holds = sum(word in d for d in docs)
        if holds:
            rarity = math.log(1 + (len(docs) - holds + 0.5) / (holds + 0.5))
            for i, d in enumerate(docs):
                n = d[word]
                scores[i] += rarity * n * (k1 + 1) / (n + k1 * (1 - b + b * lengths[i] / average))
    return scores


def rank(question, text, cut="clause", topics=True, k=K):
    """Return the k best (score, passage), or all of them in order when k is None.

    With topics, a passage in contract language gets a lift.
    """
    passages = cut_by_clause(text) if cut == "clause" else cut_by_length(text)
    if not passages:
        return []
    scores = bm25(question, passages)
    if topics:
        lift = max(scores) or 1.0
        for name in topics_of(question):
            clause = re.compile(TOPICS[name][1], re.I)
            for i, p in enumerate(passages):
                hits = len(clause.findall(p))
                scores[i] += lift * min(hits, 3) / 2
    order = sorted(range(len(passages)), key=lambda i: -scores[i])
    if k is None:
        return [(scores[i], passages[i]) for i in order]
    return [(scores[i], passages[i]) for i in order[:k] if scores[i] > 0]


# ---------------------------------------------------------------- the door the flow uses
def file_of(agreement_id):
    links = CLEAN / "agreements.json"
    return json.loads(links.read_text(encoding="utf-8")).get(agreement_id, "") if links.exists() else ""


def search(question, agreement_id):
    """Return (file name, every passage, best first). ("", []) means we have no readable file.

    The flow reads the best ones first, and the rest only before it says that there is no clause.
    """
    file = file_of(agreement_id)
    text = read_file(file)
    return (file, [p for _, p in rank(question, text, k=None)]) if text else ("", [])
