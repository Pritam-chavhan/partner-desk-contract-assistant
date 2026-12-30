"""R7: check, in code, that a quote really is in the agreement.

The model only proposes a quote. We look for the same words, in the same order, in the file.
If we find them we return the file's own wording, not the model's copy.
Like the client's scorer, we compare words only: case, punctuation and line breaks are ignored.
"""
import re

MIN_WORDS, MAX_WORDS = 5, 120      # the client's limits for one quote
WORD = re.compile(r"[A-Za-z0-9]+")


def locate(quote, text):
    """Return (start, end) of the quote in the text, or None if the words are not there in order."""
    wanted = [w.lower() for w in WORD.findall(quote)]
    if not MIN_WORDS <= len(wanted) <= MAX_WORDS:
        return None

    places = list(WORD.finditer(text))          # every word of the file and where it sits
    words = [m.group().lower() for m in places]
    for i in range(len(words) - len(wanted) + 1):
        if words[i] == wanted[0] and words[i:i + len(wanted)] == wanted:
            return places[i].start(), places[i + len(wanted) - 1].end()
    return None


def find_quote(quote, text):
    """Return the agreement's own words for this quote, or None if they are not there."""
    place = locate(quote, text)
    return " ".join(text[place[0]:place[1]].split()) if place else None


def check_quotes(quotes, text):
    """Split quotes into (found, missing). Found ones carry the file's own wording."""
    found, missing = [], []
    for quote in quotes:
        original = find_quote(quote, text)
        if original:
            found.append(original)
        else:
            missing.append(quote)
    return found, missing
