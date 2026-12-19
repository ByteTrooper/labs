"""Turn a real posting's own requirement lines into interview questions.

Deterministic: keyword rules, no model, no network. Every question quotes the
line it came from so a reader can check that it belongs to this posting.
"""

import re

# category -> (matcher, question template, what a strong answer names)
RULES = [
    ("testing", re.compile(r"\b(unit test|testing|pytest|test coverage|validation)\b", re.I),
     "This posting asks you to {line}. Tell me about a test you wrote that caught a bug a reviewer would have missed.",
     "the test, the bug it caught, and what broke without it"),
    ("performance", re.compile(r"\b(scalab|latency|performance|optimi[sz]|throughput|concurrent)\b", re.I),
     "The line here is {line}. Walk me through the last time you made something faster, with the number before and after.",
     "a measured before and after, not a claim of speed"),
    ("data", re.compile(r"\b(sql|mysql|postgres|mongo|data engineering|etl|parse|pipeline)\b", re.I),
     "You would be doing this: {line}. Given a table of 1.4 million applications, how do you find the postings nobody ever opened?",
     "a group by, a filter on status, and a thought about the rows that never moved"),
    ("framework", re.compile(r"\b(django|flask|react|node|spring|rails|fastapi)\b", re.I),
     "This posting names a framework: {line}. You inherit an app in it with no tests and one bad deploy a week. What do you do in week one?",
     "a specific first move, in that framework, with why that order"),
    ("api", re.compile(r"\b(api|rest|grpc|integration|webhook|s3)\b", re.I),
     "The integration line is {line}. The other side goes down for ten minutes. What does your caller see and what do you retry?",
     "a timeout, a retry policy, and what is safe to retry twice"),
    ("process", re.compile(r"\b(agile|scrum|client|customer|stakeholder|deliver|documentation)\b", re.I),
     "This asks for {line}. Tell me about a delivery you had to renegotiate, and what you said to the person waiting.",
     "the new date, the reason, and who was told before it slipped"),
    ("ml", re.compile(r"\b(machine learning|deep learning|nlp|pytorch|tensorflow|llm|model)\b", re.I),
     "The model line is {line}. How do you decide a model is good enough to ship?",
     "an evaluation set, a metric, and the case where it fails"),
    ("cloud", re.compile(r"\b(aws|azure|gcp|kubernetes|docker|deploy|ci/cd)\b", re.I),
     "This line is about running it: {line}. What does your deploy look like on a bad day?",
     "the rollback, the health check, and who is paged"),
]

FALLBACK = ("general", None,
            "The posting says: {line}. Give me a concrete example from your own work that proves it.",
            "a specific situation, what you did, and the result in numbers")


def requirement_lines(description, limit=40):
    """Bullet or sentence lines from the posting that name something checkable."""
    out = []
    for raw in (description or "").splitlines():
        line = raw.strip(" \t-*\u2022")
        if len(line) < 25:
            continue
        if not re.search(r"[a-zA-Z]", line):
            continue
        out.append(line)
        if len(out) >= limit:
            break
    return out


def questions(description, n=5):
    lines = requirement_lines(description)
    picked, used = [], set()
    for cat, matcher, tmpl, listen in RULES:
        for line in lines:
            if matcher.search(line) and line not in used:
                used.add(line)
                picked.append({"category": cat, "jd_line": line,
                               "question": tmpl.format(line=shorten(line)), "listen_for": listen})
                break
        if len(picked) >= n:
            break
    i = 0
    while len(picked) < n and i < len(lines):
        line = lines[i]
        i += 1
        if line in used:
            continue
        used.add(line)
        picked.append({"category": FALLBACK[0], "jd_line": line,
                       "question": FALLBACK[2].format(line=shorten(line)), "listen_for": FALLBACK[3]})
    return picked


def shorten(line, words=22):
    parts = line.split()
    if len(parts) <= words:
        return '"' + line.rstrip(".") + '"'
    return '"' + " ".join(parts[:words]).rstrip(",") + ' ..."'
