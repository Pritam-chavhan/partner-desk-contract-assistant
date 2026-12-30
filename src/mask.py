"""R8: hide the desk's personal data before anything goes to a model.

Agreement text is public, so it is sent as it is. A question or a mail from the desk is not,
so it passes through mask() first. The order matters:

  1. e-mail and UPI addresses   (they contain names, so they go before names)
  2. bank codes (IFSC)
  3. long numbers               (phones, accounts, payment references: 10 digits or more)
  4. names                      (people we know from the hand-over, then name-shaped text)
  5. unknown capitalised words  (a word that no agreement uses is probably someone's name)

An agreement number such as AGR-4169 has only four digits, so step 3 leaves it alone.
The retriever needs it.
"""
import csv
import io
import re
import zipfile

EMAIL = re.compile(r"[\w.%+-]+@[\w-]+(?:\.[\w-]+)*")
IFSC = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", re.I)
LONG_NUMBER = re.compile(r"\+?\d(?:[ \-().]{0,2}\d){9,}")

NAME = r"[A-Z][a-z]+(?: [A-Z][a-z]+){1,2}"
SENDER = re.compile(rf"^(?:From|To|Cc):\s*\"?({NAME})\"?\s*<", re.M)
SIGNATURE = re.compile(rf"^({NAME}),", re.M)
TITLED = re.compile(r"\b(Mr|Mrs|Ms|Dr|Shri|Smt)\.? [A-Z][a-z]+(?: [A-Z][a-z]+)?")
HONORIFIC = re.compile(r"\b[A-Z][a-z]+(?= (?:bhai|ben|ji|sir|madam)\b)")
PEOPLE_COLUMN = re.compile(r"owner|contact|manager|analyst|approv|prepared", re.I)


def names_from_handover(zip_path):
    """Collect the names of the desk's people from the hand-over, on our own machine."""
    names = set()
    with zipfile.ZipFile(zip_path) as z:
        for path in z.namelist():
            if path.endswith(".txt") and "/mail/" in path:
                text = z.read(path).decode("utf-8", "replace")
                names.update(SENDER.findall(text) + SIGNATURE.findall(text))
            elif path.endswith(".csv"):
                text = z.read(path).decode("utf-8-sig", "replace")
                for row in csv.DictReader(io.StringIO(text)):
                    for column, value in row.items():
                        if column and value and PEOPLE_COLUMN.search(column):
                            names.update(re.findall(NAME, str(value)))
    return names


EVERYDAY = set("""ask tell show explain compare hi hello hey dear thanks sorry kindly urgent asap cap english hindi
 indian kya kab kaise kaun kitna kitne agar hum doesn isn aren don didn won hasn haven wasn couldn shouldn""".split())


def words_of_agreements(opening=400):
    """Words we know are not people: used in small letters in an agreement, or in its opening.

    The opening names the two companies. The people who signed come at the end, so they stay unknown.
    """
    from src.ingest import CLEAN

    known = set()
    for path in CLEAN.glob("doc_*.txt"):
        found = re.findall(r"[A-Za-z]+", path.read_text(encoding="utf-8"))
        known.update(w.lower() for n, w in enumerate(found) if w.islower() or n < opening)
    return known | EVERYDAY if known else known


def mask(text, names=(), known_words=None):
    """Return the text with personal data replaced by labels such as [PERSON]."""
    text = EMAIL.sub("[EMAIL]", text)
    text = IFSC.sub("[BANK_CODE]", text)
    text = LONG_NUMBER.sub("[NUMBER]", text)

    # Full names in any case, longest first, so "Asha Rao Patel" goes before "Asha Rao".
    for name in sorted(names, key=len, reverse=True):
        pattern = r"\b" + r"\s+".join(map(re.escape, name.split())) + r"\b"
        text = re.sub(pattern, "[PERSON]", text, flags=re.I)
    # Then a first name or a surname alone, only when written with a capital letter.
    for part in {p for name in names for p in name.split() if len(p) > 2}:
        text = re.sub(rf"\b{re.escape(part)}\b", "[PERSON]", text)

    text = TITLED.sub("[PERSON]", text)
    text = HONORIFIC.sub("[PERSON]", text)
    if known_words:
        text = re.sub(r"\b[A-Z][a-z]{2,}\b",
                      lambda m: m.group() if m.group().lower() in known_words else "[PERSON]", text)
    return re.sub(r"\[PERSON\](?: \[PERSON\])+", "[PERSON]", text)
