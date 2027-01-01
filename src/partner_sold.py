"""The bonus question: a partner has been bought. One page for the Head of the desk.

    python -m src.partner_sold Purolator
    python -m src.partner_sold AGR-3503

The register names the agreements, the agreement answers the two questions, and the ledger gives
the payments. The ledger is added up here, in code. No ledger or register row is sent to a model.
"""
import argparse
import csv
import io
import json
import os
import re
import zipfile
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from src.ingest import read_file
from src.register_check import HANDOVER, name_match, name_words, read_register

AGREEMENTS = Path("data/clean/agreements.json")
QUESTIONS = [("If control changes", "What can each side do if {partner} is bought by another company?"),
             ("Assignment", "Is consent needed to assign this agreement to someone else?")]


def read_ledger(zip_path=HANDOVER):
    with zipfile.ZipFile(zip_path) as z:
        path = next(p for p in z.namelist() if "/finance/" in p and p.endswith(".csv"))
        return list(csv.DictReader(io.StringIO(z.read(path).decode("utf-8-sig"))))


def agreement_number(value):
    """agr-4169, AGR 4169 and AGR4169 are one agreement."""
    match = re.search(r"AGR[\s_-]*(\d{4})", value or "", re.I)
    return f"AGR-{match.group(1)}" if match else ""


def amount(value):
    """'Rs 2.50 lakh', '2,50,000.00' and '(250000.00)' are one amount. The sign comes from DR_CR."""
    number = re.search(r"\d[\d,]*(?:\.\d+)?", value or "")
    if not number:
        raise ValueError("amount not readable")
    paid = float(number.group().replace(",", ""))
    return round(paid * 100_000, 2) if "lakh" in value.lower() else paid


def day(value):
    for form in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(value.strip(), form).date()
        except ValueError:
            continue
    raise ValueError("date not readable")


def payments(rows, number):
    """Add up one agreement. A payment posted twice counts once, and a reversal is taken off."""
    out = {"total": {}, "payments": 0, "twice": 0, "reversed": 0, "first": None, "last": None}
    seen = set()
    for r in rows:
        if agreement_number(r["AGR_REF"]) != number:
            continue
        money, currency, side = amount(r["AMOUNT"]), r["CURRENCY"].strip().upper(), r["DR_CR"].strip().upper()
        line = (r["PAYMENT_REF"].strip(), side, money, currency, r["POSTING_DATE"].strip())
        if line in seen:
            out["twice"] += 1
            continue
        seen.add(line)
        if side == "CR":
            money, out["reversed"] = -money, out["reversed"] + 1
        else:
            out["payments"] += 1
            when = day(r["POSTING_DATE"])
            out["first"], out["last"] = min(out["first"] or when, when), max(out["last"] or when, when)
        out["total"][currency] = round(out["total"].get(currency, 0) + money, 2)
    return out


def rupees(value):
    """1234567.5 -> 12,34,567.50"""
    whole, part = f"{abs(value):.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return ("-" if value < 0 else "") + (f"{head},{tail}" if head else tail) + "." + part


def agreements_of(partner, rows, openings=None):
    """Every agreement of one partner, by its number or by a name in the register.

    The register has mistakes, so a name it does not know is looked for in the agreements themselves.
    openings: {agreement number: the first lines of its agreement}
    """
    number = agreement_number(partner)
    out = {}
    for r in rows:
        key = r["AGR_ID"].strip()
        for column in ("PARTY_A", "PARTY_B"):
            wanted = set(name_words(partner))
            if key == number or (not number and wanted <= set(name_words(r[column])) | set(r[column].lower().split())):
                out.setdefault(key, (r["PARTY_A"].strip(), r["PARTY_B"].strip()))
    if not out and not number:
        plain = re.sub(r"[^a-z0-9]", "", partner.lower())
        for r in rows:
            key = r["AGR_ID"].strip()
            if len(plain) > 3 and plain in re.sub(r"[^a-z0-9]", "", (openings or {}).get(key, "").lower()):
                out.setdefault(key, (r["PARTY_A"].strip(), r["PARTY_B"].strip()))
    return out


def page(partner, register, ledger, answer=None, openings=None):
    """answer(agreement number, question) -> the flow's answer, or None when no model is set up."""
    found = agreements_of(partner, register, openings)
    if not found:
        return f"Neither the register nor an agreement names {partner}."
    out = [f"{partner} HAS BEEN BOUGHT", ""]
    for number, parties in found.items():
        out += [f"{number}: {parties[0]} and {parties[1]}", ""]
        for heading, question in QUESTIONS:
            name = partner if not agreement_number(partner) else "one side"
            if answer is None:
                out += [f"  {heading}: not asked, because no model is set up in .env", ""]
                continue
            r = answer(number, question.format(partner=name))
            out.append(f"  {heading}: {r['answer']}")
            out += [f"    \"{c['quote']}\"\n    {c['file']}" for c in r["citations"]] + [""]
        p = payments(ledger, number)
        if not p["payments"]:
            out += ["  Paid in FY 2025-26: the ledger has no payment under this agreement.", ""]
            continue
        total = " and ".join(f"{c} {rupees(v) if c == 'INR' else format(v, ',.2f')}" for c, v in p["total"].items())
        out.append(f"  Paid in FY 2025-26: {total}")
        out.append(f"    {p['payments']} payments, {p['first']:%d %b %Y} to {p['last']:%d %b %Y}. "
                   f"Posted twice and counted once: {p['twice']}. Reversed and taken off: {p['reversed']}.")
        if len(p["total"]) > 1:
            out.append("    The two currencies are kept apart. We do not convert them.")
        out.append("")
    lost = sum(not agreement_number(r["AGR_REF"]) and name_match(partner, r["PARTY"]) == 1 for r in ledger)
    if lost and not agreement_number(partner):
        out.append(f"{lost} ledger line(s) name this partner without an agreement number. They are not in the total.")
    out.append("A person should read the quoted clause before the call.")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description="One page on a partner that changes hands.")
    p.add_argument("partner", help="a name such as Purolator, or an agreement number")
    a = p.parse_args()
    load_dotenv()
    answer = None
    if (os.getenv("API_KEY") or os.getenv("OPENROUTER_API_KEY")) and os.getenv("MODEL"):
        from src.flow import answer_question, ready_flow
        flow = ready_flow(second_reader=True)      # an invented clause is the worst mistake here
        answer = lambda number, question: answer_question(flow, "SOLD", question, number)
    links = json.loads(AGREEMENTS.read_text(encoding="utf-8"))
    openings = {number: read_file(file)[:1500] for number, file in links.items() if file}
    print(page(a.partner, read_register(), read_ledger(), answer, openings))


if __name__ == "__main__":
    main()
