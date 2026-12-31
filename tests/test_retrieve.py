"""Checks for passages, search and the thin pipeline."""
import src.thin as thin
from src.compare_search import join, place_of
from src.retrieve import bm25, cut_by_clause, rank

TEXT = """1. Appointment. The Supplier appoints the Buyer to sell the goods in the area named in the schedule, and the Buyer accepts this work on the terms below.
2. Payment. The Buyer shall pay each invoice within thirty days of the date of the invoice by bank transfer to the account that the Supplier has named.
3. Termination. Either party may terminate this Agreement without cause upon ninety days written notice sent to the other party at the address above."""


def test_agreement_is_cut_at_its_clauses():
    assert [p[:2] for p in cut_by_clause(TEXT)] == ["1.", "2.", "3."]


def test_a_rare_word_scores_more_than_a_common_one():
    scores = bm25("invoice", cut_by_clause(TEXT))
    assert scores[1] == max(scores) and scores[0] == 0


def test_the_desks_words_find_the_contracts_words():
    assert rank("Can we walk away with no reason?", TEXT)[0][1].startswith("3.")


def test_thin_pipeline_quotes_or_declines(monkeypatch):
    monkeypatch.setattr(thin, "read_file", lambda name: TEXT if name else "")
    good = thin.answer("Can we walk away with no reason?", "a.txt", "clause", True, True)
    assert good["route"] == "answer" and "without cause" in good["citations"][0]["quote"]
    assert thin.answer("What insurance must the Buyer carry?", "a.txt", "clause", True, True)["route"] == "decline"
    assert thin.answer("Anything?", "", "clause", True, True)["route"] == "decline"


def test_the_flow_can_ask_for_every_passage():
    assert len(rank("Can we walk away with no reason?", TEXT, k=None)) == 3


def test_joining_two_searches_rewards_a_passage_both_like():
    assert join(["a", "b", "c"], ["b", "c", "a"])[0] == "b"


def test_the_place_of_a_clause_is_counted_from_one():
    assert place_of(["Either party may terminate this Agreement without cause"], cut_by_clause(TEXT)) == 3
    assert place_of(["The Supplier shall insure the goods"], cut_by_clause(TEXT)) == 0
