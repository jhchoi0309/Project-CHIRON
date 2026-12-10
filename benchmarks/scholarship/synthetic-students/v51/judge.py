"""Three-valued judge: one synthetic student (flat facts) x one rule tree.

The student is described as of the notice's application period, so term and
as-of qualifiers on leaves are ignored here. Unknown facts or unsupported
leaves give "unknown", never "unmet".
"""

import re
from decimal import Decimal

SELF = "[본인확인]"
SCALES = (Decimal("4.0"), Decimal("4.3"), Decimal("4.5"))
_OPS = {
    "gte": lambda a, b: a >= b,
    "gt": lambda a, b: a > b,
    "lte": lambda a, b: a <= b,
    "lt": lambda a, b: a < b,
    "eq": lambda a, b: a == b,
}


def _core(name):
    return re.sub(r"^(국립|사립)|\s", "", str(name or ""))


_REGION_SUFFIX = re.compile(r"(특별자치시|특별자치도|특별시|광역시|자치시|시|군|구|도)$")


def norm_region(name):
    """'인천광역시' / '인천시' / '인천' -> '인천'; a two-level name keeps its last part."""
    token = str(name or "").split()[-1:] or [""]
    core = _REGION_SUFFIX.sub("", token[0])
    return core if len(core) >= 2 else token[0]


def _in_residence(region, s):
    here = s.get("residence", ["", 0])
    return norm_region(region) in {norm_region(t) for t in str(here[0]).split()}, here


def _cmp(actual, leaf):
    if actual is None:
        return "unknown"
    op = leaf.get("op", "eq")
    expected = leaf["value"]
    if op == "between":
        lo, hi = (Decimal(str(v)) for v in expected)
        return "met" if lo <= Decimal(str(actual)) <= hi else "unmet"
    if op not in _OPS:
        return "unknown"
    return "met" if _OPS[op](Decimal(str(actual)), Decimal(str(expected))) else "unmet"


def _bool(flag):
    return "unknown" if flag is None else "met" if flag else "unmet"


def _gpa(student, period, threshold, scale):
    row = student.get("gpa", {}).get(period)
    if row is None:
        return None
    ratio = Decimal(str(row)) / Decimal(str(student["gpa_scale"]))
    scales = [Decimal(str(scale))] if scale else [s for s in SCALES if s >= threshold]
    outcomes = {ratio * s >= threshold for s in scales}
    return outcomes.pop() if len(outcomes) == 1 else None


def _check(leaf, s):
    checks = s.get("checks", {})
    key = leaf["value"]
    if key == "guardian_residence":
        row = checks.get("guardian_residence")
        if row is None:
            return "unknown"
        return _bool(norm_region(row[0]) == norm_region(leaf.get("region")) and row[1] >= leaf.get("years", 0))
    if key == "hometown_school":
        row = checks.get("hometown_school")
        return "unknown" if row is None else _bool(norm_region(row) == norm_region(leaf.get("region")))
    if key == "volunteer_hours":
        hours = checks.get("volunteer_hours")
        return "unknown" if hours is None else _bool(hours >= leaf.get("hours", 1))
    return _bool(checks.get(key))


def leaf_state(leaf, s):
    kind = leaf.get("kind")
    value = leaf.get("value")
    try:
        if kind == "check":
            return _check(leaf, s)
        if kind == "unparsed" or kind is None:
            return "unknown"
        if kind == "institution_name":
            return _bool(_core(s.get("institution")) == _core(value))
        if kind == "prior_award":
            # v5.1: a reported award decides only when it names the same program;
            # otherwise the student is asked (never assumed not to hold it).
            key = re.sub(r"\s|금$", "", str(value or ""))
            for award in s.get("prior_awards", []) or []:
                got = re.sub(r"\s|금$", "", str(award))
                if len(key) >= 3 and (key in got or got in key):
                    return "met"
            return "unknown"
        if kind in ("education_level", "enrollment", "institution_type"):
            return _bool(s.get(kind) == value) if s.get(kind) else "unknown"
        if kind == "citizenship":
            # v4.6: citizenship is an optional fact; undeclared -> ask, never assume
            if not s.get("citizenship"):
                return "unknown"
            return _bool(s.get("citizenship") == value)
        if kind == "major":
            return _bool(str(value).replace("학과", "") in str(s.get("major", "")))
        if kind == "year_in":
            return _bool(s.get("year") in value)
        if kind in ("multichild", "regular_semester_exceeded"):
            return _bool(s.get(kind) == value)
        if kind == "credits":
            return _cmp(s.get("credits", {}).get(leaf.get("period", "previous_term")), leaf)
        if kind == "percentile":
            return _cmp(s.get("percentile", {}).get(leaf.get("period", "previous_term")), leaf)
        if kind in ("aid_bracket", "age", "registered_semesters"):
            return _cmp(s.get(kind), leaf)
        if kind == "residency_months":
            inside, here = _in_residence(leaf.get("region", ""), s)
            return _cmp(here[1] if inside else 0, leaf)
        if kind == "region":
            # the most specific part of the notice's region must be in the student's address
            return _bool(_in_residence(value, s)[0])
        if kind == "score_100":
            return _cmp(s.get("score_100", {}).get(leaf.get("period", "previous_term")), leaf)
        if kind == "entry_type":
            return _bool(s.get("entry_type") == value) if s.get("entry_type") else "unknown"
        if kind == "gpa" and leaf.get("period") in ("unspecified", "any"):
            kind = "gpa_robust"
        if kind == "gpa":
            if leaf.get("op", "gte") != "gte":
                return "unknown"
            # no scale given: met/unmet only if it holds under every plausible scale
            out = _gpa(s, leaf.get("period", "previous_term"), Decimal(str(value)), leaf.get("scale"))
            return _bool(out)
        if kind == "gpa_robust":
            period = leaf.get("period", "unspecified")
            periods = ["previous_term", "cumulative"] if period in ("unspecified", "any") else [period]
            outs = [_gpa(s, p, Decimal(str(value)), leaf.get("scale")) for p in periods]
            if period == "any":
                return "met" if True in outs else "unmet" if all(o is False for o in outs) else "unknown"
            return "met" if all(o is True for o in outs) else "unmet" if False in outs else "unknown"
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return "unknown"
    return "unknown"


def judge(node, s, favorable=False, negated=False):
    """Kleene evaluation. ``favorable``: open [본인확인] items resolve for the
    applicant (an excluded fact under ``not`` is assumed absent)."""
    if "kind" in node:
        state = leaf_state(node, s)
        asked = str(node.get("value", "")).startswith(SELF) or node.get("kind") == "prior_award"
        if state == "unknown" and favorable and asked:
            return "unmet" if negated else "met"
        return state
    if node["operator"] == "not":
        inner = judge(node["conditions"][0], s, favorable, not negated)
        return {"met": "unmet", "unmet": "met"}.get(inner, "unknown")
    values = [judge(c, s, favorable, negated) for c in node["conditions"]]
    win, lose = ("unmet", "met") if node["operator"] == "all" else ("met", "unmet")
    if win in values:
        return win
    return lose if all(v == lose for v in values) else "unknown"


def open_items(node, s, negated=False):
    if "kind" in node:
        if leaf_state(node, s) == "unknown" and node.get("kind") == "prior_award":
            return [("해당 없음: " if negated else "") + str(node.get("value")) + " 수혜"]
        if leaf_state(node, s) == "unknown" and str(node.get("value", "")).startswith(SELF):
            text = node["value"][len(SELF):].strip()
            return [("해당 없음: " if negated else "") + text]
        return []
    if node["operator"] == "not":
        return open_items(node["conditions"][0], s, not negated)
    return [item for c in node["conditions"] for item in open_items(c, s, negated)]


def label(node, s):
    state = judge(node, s)
    if state == "met":
        return "ELIGIBLE"
    if state == "unmet":
        return "INELIGIBLE"
    if judge(node, s, favorable=True) == "met":
        return "CONDITIONAL"
    return "NEEDS_VERIFICATION"
