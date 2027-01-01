"""The bonus page. Every row here is made up."""
from src.partner_sold import agreement_number, agreements_of, amount, page, payments, rupees

REGISTER = [{"AGR_ID": "AGR-1111", "PARTY_A": "Alpha Foods Inc.", "PARTY_B": "Beta Mills Ltd"},
            {"AGR_ID": "AGR-2222", "PARTY_A": "Alpha Foods Inc.", "PARTY_B": "Gamma Oils"}]


def paid(ref="1", money="250000.00", side="DR", currency="INR", number="AGR-1111", day="2025-05-01"):
    return {"AGR_REF": number, "PARTY": "Beta Mills", "AMOUNT": money, "CURRENCY": currency, "DR_CR": side,
            "PAYMENT_REF": ref, "POSTING_DATE": day}


def test_one_number_and_one_amount_in_many_forms():
    assert {agreement_number(x) for x in ("AGR-1111", "agr1111", "AGR 1111", "AGR-1111 ")} == {"AGR-1111"}
    assert agreement_number("") == ""
    assert {amount(x) for x in ("250000", "2,50,000.00", "Rs 2.50 lakh", "(250000.00)")} == {250000.0}
    assert rupees(1234567.5) == "12,34,567.50" and rupees(999) == "999.00" and rupees(100000) == "1,00,000.00"


def test_double_entries_count_once_and_reversals_come_off():
    rows = [paid("1"), paid("1"), paid("2", "Rs 1.00 lakh"), paid("3", "50000"), paid("3", "(50000)", "CR"),
            paid("4", "900", currency="USD"), paid("5", number="AGR-2222")]
    p = payments(rows, "AGR-1111")
    assert p["total"] == {"INR": 350000.0, "USD": 900.0}
    assert (p["payments"], p["twice"], p["reversed"]) == (4, 1, 1)


def test_two_equal_payments_with_their_own_references_both_count():
    assert payments([paid("1"), paid("2")], "AGR-1111")["total"] == {"INR": 500000.0}


def test_a_partner_is_found_by_name_or_number():
    assert list(agreements_of("Alpha", REGISTER)) == ["AGR-1111", "AGR-2222"]
    assert list(agreements_of("agr 2222", REGISTER)) == ["AGR-2222"]
    assert agreements_of("Nobody", REGISTER) == {}
    # a name the register spells wrongly is still found in the agreement
    assert list(agreements_of("Delta-Farms", REGISTER, {"AGR-2222": "between Alpha Foods and Delta Farms"})) == ["AGR-2222"]


def test_the_page_never_gives_ledger_data_to_the_model():
    asked = []

    def answer(number, question):
        asked.append(question)
        return {"answer": "I found no clause on this point.", "citations": []}

    text = page("Beta", REGISTER, [paid(), paid("9", number="")], answer)
    assert "INR 2,50,000.00" in text and "I found no clause" in text and "1 ledger line(s)" in text
    assert len(asked) == 2 and not any("2,50,000" in q or "250000" in q for q in asked)
