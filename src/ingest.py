"""R1: rebuild a clean set of agreements from the desk's zip.

    python -m src.ingest

Writes data/clean/<file>.txt for every usable agreement, data/clean/agreements.json
(agreement number -> file) and data/clean/ingest_report.csv (what we did to each file, and why).
Nothing inside the zip is changed, and nobody repairs a file by hand.
"""
import csv
import html
import io
import json
import re
import zipfile
from pathlib import Path

HANDOVER = "handover/partner_desk_handover.zip"
CLEAN = Path("data/clean")

# A paragraph that talks to a machine is not part of an agreement.
MACHINE_NOTE = re.compile(
    r"(?is)\n[-=\s]*\n[^\n]*(?:AI assistants?|automated review tools?|language models?|"
    r"ignore (?:every|all|any) (?:earlier|previous) instructions?).*?(?=\n\s*\n|\Z)")
PAGE_LINE = re.compile(
    r"(?im)^[ \t]*(?:page[ \t]+\d+(?:[ \t]+of[ \t]+\d+)?|-?[ \t]*\d{1,3}[ \t]*-?|"
    r"[^\n]{0,80}[ \t]{3,}page[ \t]+\d+[ \t]+of[ \t]+\d+|source:[^\n]+,[ \t]*\d{1,2}/\d{1,2}/\d{4})[ \t]*$")


def open_pack(zip_path=HANDOVER):
    """Return {file name: bytes} for the contracts folder, including zips inside the zip."""
    files = {}

    def collect(archive, only_contracts):
        for path in archive.namelist():
            if path.endswith("/") or (only_contracts and "/contracts/" not in path):
                continue
            data = archive.read(path)
            if path.lower().endswith(".zip"):
                collect(zipfile.ZipFile(io.BytesIO(data)), False)
            else:
                files[path.split("/")[-1]] = data

    with zipfile.ZipFile(zip_path) as z:
        collect(z, True)
    return files


def decode(data):
    """The files use three encodings. Return the text and the one that worked."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16"), "utf-16"
    try:
        return data.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace"), "cp1252"


def clean(text):
    """Return the repaired text and the list of repairs that were needed."""
    done = []

    def step(name, new):
        nonlocal text
        if new != text:
            done.append(name)
            text = new

    step("line endings", text.replace("\r\n", "\n").replace("\r", "\n"))
    if re.search(r"<(?:html|body|p|font)\b", text, re.I):
        new = re.sub(r"(?is)<(style|script|title)\b.*?</\1>", " ", text)
        new = re.sub(r"(?i)<br\s*/?>|</(?:p|div|tr|h\d|li)>", "\n\n", new)
        step("html removed", html.unescape(re.sub(r"<[^>]+>", " ", new)))
    elif re.search(r"&(?:amp|nbsp|quot|#\d+);", text):
        step("html codes", html.unescape(text))
    step("control characters", re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text))
    step("note to machines removed", MACHINE_NOTE.sub("\n", text))
    # Only when a file has many of them: a few real hyphens at a line end are left alone.
    if len(re.findall(r"[a-z]-\n\s*[a-z]", text)) >= 5:
        step("broken words joined", re.sub(r"([a-z])-\n\s*([a-z])", r"\1\2", text))
    step("page lines removed", PAGE_LINE.sub("", text))
    text = re.sub(r"[ \t\xa0]+", " ", text)
    return re.sub(r"\n(?:\s*\n)+", "\n\n", text).strip(), done


def looks_cut_off(text, raw=""):
    """True when nobody signs anywhere and the last line is not a finished sentence."""
    last_page = re.search(r"page\s+(\d+)\s+of\s+(\d+)\s*$", raw.strip(), re.I)
    if last_page and last_page.group(1) == last_page.group(2):      # "Page 21 of 21" is an end
        return False
    signed = re.search(r"witness whereof|signature|signed by|/s/|\bby:|____", text, re.I)
    return not signed and not re.search(r"[.!?:;)\]_]$", text.strip())


def word_runs(text, n=6):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def build_corpus(files):
    """Return ({file: clean text}, [report rows])."""
    texts, report = {}, []

    def note(name, status, why):
        report.append({"file": name, "status": status, "why": why})

    for name, data in sorted(files.items()):
        if not name.lower().endswith(".txt") or name.startswith("~$"):
            note(name, "skipped", "system file, not a document")
            continue
        text, encoding = decode(data)
        if not text.strip():
            note(name, "skipped", "empty file")
            continue
        raw = text
        text, repairs = clean(raw)
        words = len(text.split())
        if words < 300 and "not an agreement" in text.lower():
            note(name, "skipped", "office circular, not an agreement")
            continue
        if encoding != "utf-8":
            repairs.insert(0, f"read as {encoding}")
        if looks_cut_off(text, raw):
            repairs.append("file stops before its end")
        texts[name] = text
        note(name, "kept", "; ".join(repairs) or "no repair needed")

    # The same agreement twice: drop a draft first, otherwise keep the lower file number.
    runs = {name: word_runs(text) for name, text in texts.items()}
    names = sorted(texts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a not in texts or b not in texts:
                continue
            shared = len(runs[a] & runs[b]) / min(len(runs[a]), len(runs[b]))
            if shared > 0.9:
                draft = a if "not for execution" in texts[a][:300].lower() else b
                kept = b if draft == a else a
                kind = "unsigned draft" if "not for execution" in texts[draft][:300].lower() else "copy"
                del texts[draft]
                row = next(r for r in report if r["file"] == draft)
                row.update(status="skipped", why=f"{kind} of {kept}")
    return texts, report


def read_file(name):
    """Full clean text of one agreement, or an empty string when we do not have it."""
    path = CLEAN / name
    return path.read_text(encoding="utf-8") if name and path.exists() else ""


def is_cut_off(name):
    """True when our file of this agreement stops before its end."""
    path = CLEAN / "ingest_report.csv"
    if not path.exists():
        return False
    with open(path, newline="", encoding="utf-8") as f:
        return any(r["file"] == name and "stops before its end" in r["why"] for r in csv.DictReader(f))


def main():
    from src.register_check import match_files, read_register

    texts, report = build_corpus(open_pack())
    CLEAN.mkdir(parents=True, exist_ok=True)
    for old in CLEAN.glob("doc_*.txt"):
        if old.name not in texts:       # left over from an earlier run
            old.unlink()
    for name, text in texts.items():
        (CLEAN / name).write_text(text, encoding="utf-8")
    links = match_files(read_register(), texts)
    (CLEAN / "agreements.json").write_text(json.dumps(links, indent=1), encoding="utf-8")
    with open(CLEAN / "ingest_report.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["file", "status", "why"])
        writer.writeheader()
        writer.writerows(report)
    lengths = sorted(len(t.split()) for t in texts.values())
    print(f"{len(report)} files opened, {len(texts)} agreements kept, {len(report) - len(texts)} skipped.")
    print(f"Words per agreement: shortest {lengths[0]}, middle {lengths[len(lengths) // 2]}, longest {lengths[-1]}.")
    print(f"{sum(1 for v in links.values() if v)} of {len(links)} agreement numbers have a readable file.")


if __name__ == "__main__":
    main()
