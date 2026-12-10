import re
"""Stage 3: a review model that looks only at what the engine held back.

Per notice (never per student) it answers two narrow kinds of question:
  * marker questions: a "단/또는/제외" line next to a condition. Is the line
    already modelled by another condition of the tree ("covered", with that
    condition's quote), unrelated to the condition ("unrelated"), or a real
    exception the tree misses ("exception")?
  * a reconciled tree R from the notice and the two extraction trees.
The engine re-checks every quote. Releases:
  * "covered" releases a hold only when the cited quote is the quote of another
    leaf of the same tree (checked mechanically) and appears in the line.
  * "unrelated" releases only exception holds on the ineligible path.
Decision over runs A, B, R: a definite label needs two agreeing runs and no
run with the opposite answer.
"""
import hashlib, json
from predict import prepare, _leaves, _squeeze, _marker_lines, _restriction_lines, decide_run
from chiron.full_document_review import _sources

POSITIVE = {"ELIGIBLE", "CONDITIONAL"}


def qid(leaf_quote, line):
    return hashlib.sha1((_squeeze(leaf_quote) + "|" + _squeeze(line)).encode()).hexdigest()[:10]


def questions(responses, body, title, posted):
    sources = _sources(body, title, posted)
    out = {}
    for r in responses:
        if not isinstance(r, dict) or not isinstance(r.get("rule"), dict):
            continue
        rule = prepare(r["rule"], sources)
        leaves = _leaves(rule)
        quotes = [_squeeze(x.get("quote", "")) for x in leaves if x.get("quote")]
        for leaf in leaves:
            if leaf["kind"] == "unparsed":
                continue
            for kind, lines in (("exception", _marker_lines(body, leaf)), ("restricting", _restriction_lines(body, leaf, quotes))):
                for line in lines:
                    i = qid(leaf.get("quote", ""), line)
                    out.setdefault(i, {"id": i, "type": kind, "condition": {k: leaf[k] for k in leaf if k != "quote"},
                                       "condition_quote": leaf.get("quote", ""), "line": line.strip()})
    return list(out.values())


R_VOTE = "no_inel"  # v4.5: R cannot make INELIGIBLE on its own; True = v4.3/v4.4, False = R never votes. Note: reconciled tree R no longer votes (v4.3/v4.4 = True)
STRICT_RESTRICTING = False  # v4.3 behaviour = True (tuning switch)


def make_release(review, body):
    answers = {a.get("id"): a for a in (review or {}).get("markers", []) if isinstance(a, dict)}

    def release(kind, leaf, line, rule):
        a = answers.get(qid(leaf.get("quote", ""), line))
        if not a:
            return False
        verdict = a.get("verdict")
        if verdict == "covered":
            cited = _squeeze(a.get("covered_by_quote", ""))
            if not cited or cited == _squeeze(leaf.get("quote", "")):
                return False
            others = [_squeeze(x.get("quote", "")) for x in _leaves(rule) if x is not leaf and x.get("kind") != "unparsed"]
            return cited in others and (cited in _squeeze(line) or _squeeze(line) in cited)
        if verdict == "unrelated":
            if kind == "exception" or not STRICT_RESTRICTING:
                # v4.4 candidate: a restricting hold is released on "unrelated"
                # only when the reviewer's evidence quote is verbatim in the
                # flagged line and in the notice body.
                if kind == "exception":
                    return True
                ev = _squeeze(a.get("evidence_quote", ""))
                return bool(ev) and ev in _squeeze(line) and ev in _squeeze(body)
        return False
    return release


def _decide3(responses, review, body, title, posted, s):
    release = make_release(review, body)
    runs = [decide_run(r, body, title, posted, s, release=release) for r in responses]
    tree = (review or {}).get("tree")
    if R_VOTE and isinstance(tree, dict):
        runs.append(decide_run({"rule": tree}, body, title, posted, s, release=release))
    labels = [l for l, _ in runs]
    n = lambda xs: sum(1 for l in labels if l in xs)
    # A marker hold the review did not release is a safety signal: no definite
    # or conditional answer while any run still holds on one.
    if any(l == "NEEDS_VERIFICATION" and "MARKER" in why for l, why in runs):
        return "NEEDS_VERIFICATION", runs
    if n({"ELIGIBLE"}) >= 2 and n({"INELIGIBLE"}) == 0 and n({"CONDITIONAL"}) == 0:
        return "ELIGIBLE", runs
    ab = labels[:len(responses)]
    if R_VOTE == "no_inel" and n({"INELIGIBLE"}) >= 2 and n(POSITIVE) == 0 and ab.count("INELIGIBLE") < 2:
        return "NEEDS_VERIFICATION", runs
    if n({"INELIGIBLE"}) >= 2 and n(POSITIVE) == 0:
        return "INELIGIBLE", runs
    if n(POSITIVE) >= 2 and n({"INELIGIBLE"}) == 0:
        return "CONDITIONAL" if n({"ELIGIBLE"}) < 2 or n({"CONDITIONAL"}) else "ELIGIBLE", runs
    return "NEEDS_VERIFICATION", runs


# v4.4: criteria said to be in an attachment that is not in the body. An
# "unrelated" release of a restricting hold is not trusted there: if the
# v4.3 rule (no such release) would not reach ELIGIBLE, answer CONDITIONAL.
_ATTACH_CRITERIA = re.compile(r"(?:자격|대상|기준|세부|상세|자세한)[^\n]{0,15}(?:붙임|첨부)(?:[^\n]{0,8}(?:참조|참고)|\s*\))")


def decide3(responses, review, body, title, posted, s):
    global STRICT_RESTRICTING
    label, runs = _decide3(responses, review, body, title, posted, s)
    if label == "ELIGIBLE" and not STRICT_RESTRICTING and "[첨부" not in body and _ATTACH_CRITERIA.search(body):
        STRICT_RESTRICTING = True
        try:
            strict, _ = _decide3(responses, review, body, title, posted, s)
        finally:
            STRICT_RESTRICTING = False
        if strict != "ELIGIBLE":
            return "CONDITIONAL", runs + [("CONDITIONAL", "ATTACHMENT_CRITERIA")]
    return label, runs
