"""Checks for masking, the quote check and the flow. No key or internet needed: the model is faked."""
import json

from src.flow import MAX_TRIES, build_flow
from src.mask import mask
from src.verify import find_quote

# The sample clause from client/sample_questions.jsonl, with the line breaks of the real file.
CONTRACT = """A.       TERM. This Agreement will be in effect for one year from the Effective Date and
will automatically renew for successive one (1) year periods unless terminated as provided
below."""
GOOD = "will automatically renew for successive one (1) year periods unless terminated"
FAKE = "the agreement renews itself every year unless one side ends it"
YES = {"settles": True, "passages": [1]}


def run(replies, passages=(CONTRACT,), file="doc_5288.txt", question="Does AGR-4169 renew?", second_reader=False):
    """Run the flow with scripted model replies. Returns the end state and what was sent."""
    replies, sent = iter(replies), []

    def ask(purpose, instructions, content):
        sent.append((purpose, content))
        return json.dumps(next(replies))

    flow = build_flow(lambda q, a: (file, list(passages)), lambda f: CONTRACT, ["Asha Rao"], ask,
                      second_reader=second_reader)
    return flow.invoke({"question": question, "agreement_id": "AGR-4169"}), sent


def test_quote_is_found_across_a_line_break():
    assert find_quote("PERIODS unless terminated, as provided below", CONTRACT) == \
        "periods unless terminated as provided below"


def test_paraphrase_changed_word_and_short_quote_are_refused():
    assert find_quote(FAKE, CONTRACT) is None
    assert find_quote(GOOD.replace("one (1)", "two (2)"), CONTRACT) is None
    assert find_quote("TERM", CONTRACT) is None


def test_masking_hides_people_and_keeps_the_agreement_number():
    mail = ("From: Asha Rao <asha.rao@desk.example>\nCan we stop AGR-8171? Ask Rao or Kiran bhai.\n"
            "M: +91 55500 12345, a/c 123456789012, IFSC ABCD0123456, upi asha@bank")
    safe = mask(mail, ["Asha Rao"])
    for secret in ("Asha", "Rao", "Kiran", "55500", "123456789012", "ABCD0123456", "@"):
        assert secret not in safe
    assert "AGR-8171" in safe


def test_good_quote_is_answered():
    end, _ = run([YES, {"answer": "It renews yearly.", "quotes": [GOOD]}])
    assert end["route"] == "answer"
    assert end["citations"] == [{"file": "doc_5288.txt", "quote": GOOD}]


def test_bad_quote_gets_a_second_try():
    end, sent = run([YES, {"answer": "x", "quotes": [FAKE]}, {"answer": "y", "quotes": [GOOD]}])
    assert end["route"] == "answer" and end["tries"] == 2
    assert FAKE in sent[-1][1]


def test_flow_stops_and_declines_after_the_last_try():
    end, _ = run([YES] + [{"answer": "x", "quotes": [FAKE]}] * MAX_TRIES)
    assert end["route"] == "decline" and end["citations"] == [] and end["tries"] == MAX_TRIES


def test_no_clause_no_passage_or_broken_reply_declines():
    assert run([{"settles": False}])[0]["route"] == "decline"
    assert run([], passages=())[0]["route"] == "decline"
    assert run(["not an object"])[0]["route"] == "decline"


def test_it_reads_the_rest_before_it_says_no():
    pages = [f"passage {n}" for n in range(1, 24)]
    end, sent = run([{"settles": False}, {"settles": False}], passages=pages)
    assert end["route"] == "decline" and "all 23 passages" in end["answer"]
    assert "passage 10" in sent[0][1] and "passage 11" not in sent[0][1] and "passage 23" in sent[1][1]


def test_a_clause_found_in_the_second_look_is_answered():
    pages = [f"passage {n}" for n in range(1, 12)] + [CONTRACT]
    end, _ = run([{"settles": False}, {"settles": True, "passages": [2]}, {"answer": "Yearly.", "quotes": [GOOD]}],
                 passages=pages)
    assert end["route"] == "answer"


def test_a_cut_off_file_is_named_in_the_decline():
    flow = build_flow(lambda q, a: ("doc_1.txt", ["x"]), lambda f: "x", (),
                      lambda *a: '{"settles": false}', cut_off=lambda f: True)
    assert "stops before its end" in flow.invoke({"question": "Any law?", "agreement_id": "AGR-1"})["answer"]


def test_a_name_nobody_told_us_about_is_hidden():
    known = {"can", "purolator", "ask", "about", "the", "renewal"}
    assert mask("Can Purolator renew? Ask Kiran about the renewal", (), known) == \
        "Can Purolator renew? Ask [PERSON] about the renewal"


def test_the_model_never_sees_the_name():
    _, sent = run([{"settles": False}], question="Asha Rao asks: does AGR-4169 renew?")
    assert "Asha" not in sent[0][1] and "[PERSON]" in sent[0][1]


YES = {"settles": True, "passages": [1]}
DRAFTED = {"answer": "Yearly.", "quotes": [GOOD]}


def test_the_second_reader_is_off_in_version_one():
    end, sent = run([YES, DRAFTED])
    assert end["route"] == "answer" and [purpose for purpose, _ in sent] == ["judge", "draft"]


def test_a_real_quote_that_misses_the_question_is_declined():
    end, sent = run([YES, DRAFTED, {"answers": False}], question="What insurance does AGR-4169 ask for?", second_reader=True)
    assert end["route"] == "decline" and end["citations"] == [] and "about something else" in end["answer"]
    assert GOOD in sent[2][1]


def test_after_a_refusal_it_still_reads_the_rest():
    pages = [CONTRACT] + [f"passage {n}" for n in range(2, 13)]
    end, _ = run([YES, DRAFTED, {"answers": False}, YES, DRAFTED, {"answers": True}], passages=pages, second_reader=True)
    assert end["route"] == "answer"


def test_a_second_reader_that_gives_no_clear_yes_means_no():
    end, _ = run([YES, DRAFTED, {}], second_reader=True)
    assert end["route"] == "decline"
