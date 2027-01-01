"""R2: compare the desk's hand-typed register with the agreements themselves.

    python -m src.register_check

Writes results/register_check.csv, one line per contradiction. We first turn both sides into the
same form (a real date, one name per law), so "NY" and "State of New York" are not a difference.
When we cannot read a fact with confidence we say nothing: a false alarm wastes the desk's time.
"""
import csv
import io
import re
import zipfile
from datetime import date, timedelta
from pathlib import Path

HANDOVER = "handover/partner_desk_handover.zip"
OUT = Path("results/register_check.csv")

MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
DAY_FIRST = re.compile(rf"(\d{{1,2}})\s*(?:st|nd|rd|th|t h)?\s*(?:day)?\s*(?:of)?\s*({MONTH})\.?,?\s*(\d{{4}})", re.I)
MONTH_FIRST = re.compile(rf"\b({MONTH})\.?\s*(\d{{1,2}})(?:st|nd|rd|th)?,?\s*(\d{{4}})", re.I)
DIGITS = re.compile(r"\b(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4}|\d{2})\b")
SHORT = re.compile(rf"\b(\d{{1,2}})-({MONTH})-(\d{{4}}|\d{{2}})\b", re.I)          # 31-Jan-99
ISO = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")

STATES = dict(zip(
    "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(),
    """alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|mississippi|missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|virginia|washington|west virginia|wisconsin|wyoming""".split("|")))
ELSEWHERE = {"england": "england", "english": "england", "united kingdom": "england", "ontario": "ontario",
             "israel": "israel", "germany": "germany", "german": "germany", "new south wales": "new south wales",
             "nsw": "new south wales", "china": "china", "prc": "china", "hong kong": "hong kong",
             "india": "india", "vanuatu": "vanuatu", "singapore": "singapore", "quebec": "quebec"}
ELSEWHERE.update({p: p for p in "scotland ireland canada australia singapore japan taiwan thailand malaysia france switzerland".split()})
SHORT_STATES = dict(zip("ala ariz ark calif colo conn del fla ill ind kan mass mich minn miss neb nev okla ore penn tenn tex wash wis wyo".split(),
    "alabama arizona arkansas california colorado connecticut delaware florida illinois indiana kansas massachusetts michigan minnesota mississippi nebraska nevada oklahoma oregon pennsylvania tennessee texas washington wisconsin wyoming".split()))
PLACES = {**{name: name for name in STATES.values()}, **ELSEWHERE}
PLACE = re.compile(r"\b(" + "|".join(sorted(PLACES, key=len, reverse=True)) + r")\b", re.I)
LAW_WORD = re.compile(r"\blaws?\b", re.I)
SETTLES = re.compile(r"govern|constru|interpret|shall apply|subject to", re.I)

COMMON = set("""inc incorporated llc ltd limited corp corporation company co plc gmbh kg pty lp llp the and of dba
 group holding holdings international communications technologies technology services systems partners""".split())


# ---------------------------------------------------------------- reading the register
def read_register(zip_path=HANDOVER):
    """The export has title lines above the header, semicolons and Windows letters."""
    with zipfile.ZipFile(zip_path) as z:
        path = next(p for p in z.namelist() if "/register/" in p and p.endswith(".csv"))
        text = z.read(path).decode("cp1252", "replace")
    lines = text.splitlines()
    top = next(i for i, line in enumerate(lines) if line.startswith("AGR_ID"))
    rows = csv.DictReader(io.StringIO("\n".join(lines[top:])), delimiter=";")
    return [r for r in rows if re.fullmatch(r"AGR-\d+", (r["AGR_ID"] or "").strip())]


# ---------------------------------------------------------------- facts in one form
def make_date(year, month, day):
    year = int(year)
    if year < 100:
        year += 1900 if year > 50 else 2000
    try:
        return date(year, int(month), int(day))
    except ValueError:
        return None


def dates_in(text):
    """Every date in the text. 11/12/98 is kept both ways round, because we cannot know."""
    found = {make_date(y, MONTHS[m[:3].lower()], d) for d, m, y in DAY_FIRST.findall(text)}
    found |= {make_date(y, MONTHS[m[:3].lower()], d) for m, d, y in MONTH_FIRST.findall(text)}
    found |= {make_date(y, MONTHS[m[:3].lower()], d) for d, m, y in SHORT.findall(text)}
    found |= {make_date(y, m, d) for y, m, d in ISO.findall(text)}
    for a, b, y in DIGITS.findall(text):
        found |= {make_date(y, a, b), make_date(y, b, a)}
    return found - {None}


def register_dates(value):
    """A register date may also be Excel's day number, such as 37642."""
    value = (value or "").strip()
    if re.fullmatch(r"\d{5}", value):
        return {date(1899, 12, 30) + timedelta(days=int(value))}
    return dates_in(value)


def places_in(text):
    return {PLACES[p.lower()] for p in PLACE.findall(text)}


def register_law(value):
    value = (value or "").strip()
    found = places_in(value)
    if not found:
        plain = value.replace(".", "")
        found = {STATES[w] for w in re.findall(r"\b[A-Z]{2}\b", plain) if w in STATES}
        found |= {SHORT_STATES[w] for w in plain.lower().split() if w in SHORT_STATES}
    return found


def agreement_laws(text):
    """Places named next to the word "law" in a sentence that settles which law applies."""
    found = set()
    for m in LAW_WORD.finditer(text):
        before, after = text[max(0, m.start() - 200):m.start()], text[m.end():m.end() + 110]
        if not SETTLES.search(before + after):
            continue
        after = re.split(r"without|exclu|except|regardless|\.\s", after)[0]
        if re.match(r"\s+(?:and[\w\s]{0,30}\s)?(?:of|in)\b", after):
            found |= places_in(after)                       # "laws of the State of Texas"
        else:
            found |= places_in(" ".join(before.split()[-3:]))   # "California law"
    return found


def name_words(name):
    words = re.findall(r"[a-z0-9]+", (name or "").lower().replace("'", "").replace("’", ""))
    special = [w for w in words if w not in COMMON and len(w) > 1]
    return special or words


def name_match(name, text):
    """Share of the name's special words that are in the text, from 0 to 1."""
    words = name_words(name)
    have = set(re.findall(r"[a-z0-9]+", text.lower().replace("'", "").replace("’", "")))
    squeezed = re.sub(r"[^a-z0-9]", "", text.lower())
    return sum(w in have or (len(w) > 5 and w in squeezed) for w in words) / len(words) if words else 0.0


# ---------------------------------------------------------------- which file belongs to which row
def file_number(value):
    digits = re.search(r"\d{4}", value or "")
    return f"doc_{digits.group()}.txt" if digits else ""


def both_parties(row, text):
    head = text[:4000] + text[-1500:]
    return name_match(row["PARTY_A"], head) + name_match(row["PARTY_B"], head)


def match_files(rows, texts):
    """Trust the register's file only if the parties are really in it; otherwise search for them.

    Returns {agreement number: file name, or "" when we have no readable file}.
    """
    links = {}
    for row in rows:
        listed = file_number(row["FILE_REF"])
        scores = {name: both_parties(row, text) for name, text in texts.items()}
        best = max(scores, key=scores.get)
        if scores.get(listed, 0) >= 1 and scores[listed] >= scores[best] - 0.5:
            links[row["AGR_ID"].strip()] = listed
        else:
            links[row["AGR_ID"].strip()] = best if scores[best] >= 1.5 else ""
    return links


# ---------------------------------------------------------------- the check itself
def check(rows, texts, copies, in_pack=()):
    """copies: {skipped file: the file we kept instead}. in_pack: every file name in the hand-over."""
    in_pack = in_pack or texts
    links, out, seen = match_files(rows, texts), [], set()

    def flag(row, field, register_value, contract_value, evidence):
        out.append({"agreement_id": row["AGR_ID"].strip(), "field": field, "register_value": register_value,
                    "contract_value": contract_value, "evidence": evidence})

    for row in rows:
        file, listed = links[row["AGR_ID"].strip()], file_number(row["FILE_REF"])
        if tuple(row.values()) in seen:         # the same line typed twice
            continue
        seen.add(tuple(row.values()))
        if not file:
            if listed not in in_pack:
                flag(row, "file", row["FILE_REF"], "", "no such file in the pack")
            continue
        text = texts[file]
        if copies.get(listed, listed) != file:
            flag(row, "file", row["FILE_REF"], file, "both parties are named in this file, not in the listed one")

        written = register_dates(row["AGR_DATE"])
        # The opening line gives the agreement's own date. Only without one do we look further.
        ours = dates_in(text[:600]) or dates_in(text[:2500]) | dates_in(text[-2500:])
        if written and ours and not written & ours:
            first = sorted(ours)[0]
            flag(row, "date", row["AGR_DATE"], first.isoformat(), "date at the start of the agreement, or at its signature")

        law, ours = register_law(row["GOV_LAW"]), agreement_laws(text)
        if law and ours and not law & ours:
            flag(row, "law", row["GOV_LAW"], " / ".join(sorted(ours)), "governing law clause")

        for column in ("PARTY_A", "PARTY_B"):
            if name_match(row[column], text) < 0.5:
                flag(row, "party", row[column], "name is not in the agreement", file)
                break
    return out


def main():
    from src.ingest import build_corpus, open_pack

    texts, report = build_corpus(open_pack())
    copies = {r["file"]: r["why"].split(" of ")[-1] for r in report if " of doc_" in r["why"]}
    rows = read_register()
    found = check(rows, texts, copies, {r["file"] for r in report})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["agreement_id", "field", "register_value", "contract_value", "evidence"])
        writer.writeheader()
        writer.writerows(found)
    print(f"{len(rows)} register rows read, {len(found)} contradictions written to {OUT}.")


if __name__ == "__main__":
    main()
