"""Decide synthetic student x notice pairs from stored full-document model runs.

Model tree -> map self-check items and scale-less GPA items -> verify every
quote against the notice -> judge with the student's facts. Definite answers
need both runs to agree; the same safety holds as in full_document_review.
"""

import re
import sys

sys.path.insert(0, "/home/user/chiron-00b/src")
from chiron.full_document_review import (  # noqa: E402
    _MARKERS, _RESTRICTING, _institution_core, _nearby, _sources, _squeeze, verify_leaf,
)

from catalog import CATALOG, map_text  # noqa: E402

KNOWN_CHECKS = set(CATALOG) | {"guardian_residence", "hometown_school", "volunteer_hours"}
from judge import SELF, judge, leaf_state  # noqa: E402

SUPPORTED = {
    "check", "gpa_robust", "unparsed", "institution_name", "education_level", "enrollment",
    "institution_type", "citizenship", "major", "year_in", "multichild",
    "regular_semester_exceeded", "credits", "percentile", "aid_bracket", "age",
    "registered_semesters", "residency_months", "region", "gpa",
}
_GPA = re.compile(r"(평점|성적|GPA|학점\s*평균)[^0-9]{0,15}(\d\.\d{1,2})\s*(?:/\s*(4\.[035]))?[^0-9]{0,6}이상")


def _gpa_item(text):
    core = text.replace("[미지원]", "").strip()
    if re.search(r"외국인|각각|두 학기|환산|이전학위|석사|학사|또는", core):
        return None
    found = _GPA.findall(core)
    if len(found) != 1:
        return None
    _, value, scale = found[0]
    if re.search(r"직전\s*학기|직전학기|\d{4}-\d학기", core) and not re.search(r"누적|전체", core):
        period = "previous_term"
    elif re.search(r"누적|전체", core) and not re.search(r"직전", core):
        period = "cumulative"
    elif re.search(r"혹은|또는", core):
        return None
    else:
        period = "unspecified"
    leaf = {"kind": "gpa_robust", "value": value, "period": period}
    if scale:
        leaf["scale"] = scale
    return leaf


def _with_quote(node, quote):
    if "kind" in node:
        return {**node, "quote": quote}
    return {**node, "conditions": [_with_quote(c, quote) for c in node["conditions"]]}


def prepare(node, sources):
    """Map items and replace every unverifiable leaf with an unknown one."""
    if not isinstance(node, dict):
        return {"kind": "unparsed", "value": "[검증기] 잘못된 노드"}
    if "kind" in node:
        quote = node.get("quote", "")
        kind = node.get("kind")
        if kind == "year_in":
            # v4.1: "N학년 M학기" in the verified quote fixes the term -> registered semesters.
            # Otherwise a school year without its term never decides a pair.
            terms = re.findall(r"(\d)\s*학년\s*(\d)\s*학기", quote)
            value = node.get("value")
            if (
                len(terms) == 1 and isinstance(value, list) and value == [int(terms[0][0])]
                and not verify_leaf(node, sources)
            ):
                year, half = (int(x) for x in terms[0])
                return {"kind": "registered_semesters", "op": "eq", "value": 2 * year - 2 + half,
                        "quote": quote, "derived": "year_term"}
            return {"kind": "unparsed", "value": "[검증기] 학기 기준 없는 학년", "quote": quote}
        if kind not in SUPPORTED:
            # v4.1: a factual condition the judge cannot read becomes an item the
            # student confirms, worded by the notice's own quote.
            if quote and not verify_leaf({"kind": "unparsed", "quote": quote}, sources):
                return {"kind": "unparsed", "value": SELF + " " + quote.strip(), "quote": quote}
            return {"kind": "unparsed", "value": "[검증기] 미지원 조건", "quote": quote}
        if kind == "unparsed":
            value = str(node.get("value", ""))
            mapped = map_text(value) if value.startswith(SELF) else None
            if mapped is None and value.startswith("[미지원]"):
                mapped = _gpa_item(value)
            if mapped is not None:
                node = _with_quote(mapped, quote)
                return prepare(node, sources) if "kind" not in node else _verified(node, sources)
        return _verified(node, sources)
    if node.get("operator") not in ("all", "any", "not") or not node.get("conditions"):
        return {"kind": "unparsed", "value": "[검증기] 잘못된 묶음"}
    if node["operator"] == "not" and len(node["conditions"]) != 1:
        return {"kind": "unparsed", "value": "[검증기] 잘못된 묶음"}
    return {"operator": node["operator"], "conditions": [prepare(c, sources) for c in node["conditions"]]}


def _verified(leaf, sources):
    reason = verify_leaf(leaf, sources)
    if not reason and leaf.get("kind") == "check":
        quoted = re.findall(r"\d+", leaf.get("quote", ""))
        for extra in ("years", "hours"):
            if extra in leaf and leaf[extra] not in (0, 1) and str(leaf[extra]) not in quoted:
                reason = "NUMBER_NOT_IN_QUOTE"
        if leaf.get("value") not in KNOWN_CHECKS:
            reason = "UNKNOWN_CHECK_KEY"
    if reason:
        return {"kind": "unparsed", "value": f"[검증기] {reason}", "quote": leaf.get("quote", "")}
    return leaf


def _leaves(node):
    if "kind" in node:
        return [node]
    return [x for c in node["conditions"] for x in _leaves(c)]


def _failing(node, s, under_any=False):
    if "kind" in node:
        return [(node, under_any)] if leaf_state(node, s) == "unmet" else []
    if judge(node, s) != "unmet":
        return []
    if node["operator"] == "all":
        return [x for c in node["conditions"] for x in _failing(c, s, under_any)]
    if node["operator"] == "not":
        return _met(node["conditions"][0], s, under_any)
    return [x for c in node["conditions"] for x in _failing(c, s, True)]


def _met(node, s, under_any):
    if "kind" in node:
        return [(node, under_any)] if leaf_state(node, s) == "met" else []
    if judge(node, s) != "met":
        return []
    if node["operator"] == "not":
        return _failing(node["conditions"][0], s, under_any)
    nested = under_any or node["operator"] == "any"
    return [x for c in node["conditions"] for x in _met(c, s, nested)]


_PROCEDURE = re.compile(r"제출|서류|증명서|신청\s*없이|계속\s*수혜")


def _uncovered_restriction(body, leaf, quotes):
    """A restricting line ("단,", "제외", "만 신청 가능") next to a leaf that no
    leaf of the tree quotes: the tree may have missed an exclusion."""
    for line in _nearby(body, leaf.get("quote", "")).splitlines():
        if not _RESTRICTING.search(line) or _PROCEDURE.search(line):
            continue
        flat = _squeeze(line)
        if not any(q and (q in flat or flat in q) for q in quotes):
            return True
    return False


def _drop_termless(node):
    if "kind" in node:
        if node["kind"] == "year_in" or node.get("derived") == "year_term":
            return {"kind": "unparsed", "value": "[검증기] 학기 기준 없는 학년", "quote": node.get("quote", "")}
        return node
    return {**node, "conditions": [_drop_termless(c) for c in node["conditions"]]}


def decide_run(response, body, title, posted_on, s, guard_restricting=True):
    if not isinstance(response, dict) or not isinstance(response.get("rule"), dict):
        return "NEEDS_VERIFICATION", "NO_RULE"
    sources = _sources(body, title, posted_on)
    rule = prepare(response["rule"], sources)
    state = judge(rule, s)
    leaves = _leaves(rule)
    quotes = [_squeeze(x.get("quote", "")) for x in leaves if x.get("quote")]
    if state == "met":
        if guard_restricting:
            for leaf in leaves:
                if leaf["kind"] != "unparsed" and _uncovered_restriction(body, leaf, quotes):
                    return "NEEDS_VERIFICATION", "MET_RESTRICTING_MARKER"
        return "ELIGIBLE", "MET"
    if state == "unmet":
        # Termless school years never prove ineligibility: decide without them.
        strict = _drop_termless(rule)
        if judge(strict, s) != "unmet":
            return "NEEDS_VERIFICATION", "TERM_UNBOUND:year_in"
        for leaf, under_any in _failing(strict, s):
            if leaf["kind"] == "year_in" or leaf.get("derived") == "year_term":
                return "NEEDS_VERIFICATION", "TERM_UNBOUND:year_in"
            if leaf["kind"] == "institution_name":
                mine = s.get("institution", "")
                if _institution_core(mine) in _squeeze(leaf["value"]) or _institution_core(leaf["value"]) in _squeeze(mine):
                    return "NEEDS_VERIFICATION", "INSTITUTION_NEAR_MATCH"
                continue
            if not under_any and _MARKERS.search(_nearby(body, leaf.get("quote", ""))):
                return "NEEDS_VERIFICATION", "EXCEPTION_MARKER:" + leaf["kind"]
        return "INELIGIBLE", "UNMET"
    if judge(rule, s, favorable=True) == "met":
        for leaf in leaves:
            if leaf["kind"] == "unparsed" and not str(leaf.get("value", "")).startswith(SELF):
                continue
            if leaf["kind"] != "unparsed" and (not guard_restricting or True) and _uncovered_restriction(body, leaf, quotes):
                return "NEEDS_VERIFICATION", "CONDITIONAL_RESTRICTING_MARKER"
        return "CONDITIONAL", "OPEN_SELF_ITEMS"
    return "NEEDS_VERIFICATION", "UNKNOWN"


def decide(responses, body, title, posted_on, s, **kw):
    runs = [decide_run(r, body, title, posted_on, s, **kw) for r in responses]
    labels = {label for label, _ in runs}
    if len(runs) >= 2 and len(labels) == 1 and labels <= {"INELIGIBLE", "ELIGIBLE"}:
        return runs[0][0], runs
    if len(runs) >= 2 and labels <= {"ELIGIBLE", "CONDITIONAL"}:
        return "CONDITIONAL", runs
    return "NEEDS_VERIFICATION", runs
