"""Read a posting's own words about how long it will wait for a joiner.

Deterministic lexicon, no model. A posting only gets a bucket when it talks
about joining at all: the word notice, an immediate joiner, or serving notice.
Anything else lands in "not stated", never in "will wait", because a page that
flatters the candidate is worth nothing. Every bucket carries the line it came
from so a reader can check the call instead of trusting it.
"""

import re

# A line has to be about joining before any number in it counts.
CONTEXT = re.compile(
    r"(notice\s*period|notice|immediate\s*join|join\s*immediately|immediate\s+availability|"
    r"serving\s+notice|short\s+notice|can\s+join)", re.I)

# Longest wait wins. Order matters: first match at the highest day count is used.
WAITS = [
    ("90", "will wait up to 90 days", 90, [r"\b90\s*days?\b", r"three\s*months?", r"\b3\s*months?\b"]),
    ("60", "will wait up to 60 days", 60, [r"\b60\s*days?\b", r"two\s*months?", r"\b2\s*months?\b"]),
    ("30", "will wait up to 30 days", 30, [r"\b30\s*days?\b", r"one\s*month", r"\b1\s*month", r"\b4\s*weeks?\b"]),
    ("15", "will wait up to 15 days", 15, [r"\b15\s*days?\b", r"two\s*weeks?", r"\b2\s*weeks?\b"]),
]

NEGOTIABLE = re.compile(r"(negotiable|serving\s+notice|short\s+notice|as\s+per\s+notice)", re.I)
IMMEDIATE = re.compile(r"(immediate\s*join\w*|join\s*immediately|immediate\s+availability|"
                       r"only\s+immediate|immediate\s+only)", re.I)

ORDER = ["90", "60", "30", "15", "negotiable", "immediate", "not_stated"]
LABELS = {"90": "will wait up to 90 days", "60": "will wait up to 60 days",
          "30": "will wait up to 30 days", "15": "will wait up to 15 days",
          "negotiable": "negotiable or serving notice", "immediate": "immediate joiners only",
          "not_stated": "no constraint stated"}


def _lines(text):
    for line in re.split(r"[\n.;]", text or ""):
        line = line.strip(" \t-*\u2022|")
        if line:
            yield line


def classify(description):
    text = (description or "").replace("\u00a0", " ")
    best = None
    for line in _lines(text):
        if not CONTEXT.search(line):
            continue
        for key, days, pats in [(k, d, p) for k, _l, d, p in WAITS]:
            if any(re.search(pat, line, re.I) for pat in pats):
                if best is None or days > best[1]:
                    best = (key, days, line[:220])
                break
    if best:
        return {"bucket": best[0], "label": LABELS[best[0]], "days": best[1], "evidence": best[2]}
    for line in _lines(text):
        if CONTEXT.search(line) and NEGOTIABLE.search(line):
            return {"bucket": "negotiable", "label": LABELS["negotiable"], "days": None, "evidence": line[:220]}
    for line in _lines(text):
        if CONTEXT.search(line) and IMMEDIATE.search(line):
            return {"bucket": "immediate", "label": LABELS["immediate"], "days": 0, "evidence": line[:220]}
    return {"bucket": "not_stated", "label": LABELS["not_stated"], "days": None, "evidence": ""}
