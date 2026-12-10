"""Decide synthetic student x notice pairs from stored full-document model runs.

Model tree -> map self-check items and scale-less GPA items -> verify every
quote against the notice -> judge with the student's facts. Definite answers
need both runs to agree; the same safety holds as in full_document_review.
"""

import re
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "src"))
from chiron.full_document_review import (  # noqa: E402
    _MARKERS, _RESTRICTING, _institution_core, _nearby, _sources, _squeeze, verify_leaf,
)

from fields import APPLICANT, FACTS, KNOWN_CHECKS, PROFILE  # noqa: E402
from judge import SELF, judge, leaf_state  # noqa: E402

SUPPORTED = {
    "check", "gpa_robust", "unparsed", "institution_name", "education_level", "enrollment",
    "institution_type", "citizenship", "major", "year_in", "multichild",
    "regular_semester_exceeded", "credits", "percentile", "aid_bracket", "age",
    "registered_semesters", "residency_months", "region", "gpa", "score_100", "entry_type",
    "prior_award",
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
            # v4.6: keep a verified termless year; it decides only when the
            # student's current year and the next one give the same answer.
            if isinstance(value, list) and not verify_leaf(node, sources):
                return {**node, "termless": True}
            return {"kind": "unparsed", "value": "[검증기] 학기 기준 없는 학년", "quote": quote}
        if kind not in SUPPORTED:
            # v4.1: a factual condition the judge cannot read becomes an item the
            # student confirms, worded by the notice's own quote.
            # v4.2: never for numeric conditions (a threshold is not a yes/no fact).
            numeric = "op" in node or isinstance(node.get("value"), (int, float)) or re.fullmatch(r"\d+(\.\d+)?", str(node.get("value", "")))
            if quote and not numeric and not verify_leaf({"kind": "unparsed", "quote": quote}, sources):
                return {"kind": "unparsed", "value": SELF + " " + quote.strip(), "quote": quote}
            return {"kind": "unparsed", "value": "[검증기] 미지원 조건", "quote": quote}
        # v5.0 layer 3: anything not cleanly linked is a question for the student
        def ask():
            if quote and not verify_leaf({"kind": "unparsed", "quote": quote}, sources):
                return {"kind": "unparsed", "value": SELF + " " + quote.strip(), "quote": quote}
            return {"kind": "unparsed", "value": "[검증기] 연결 불가", "quote": quote}
        if node.get("confidence") == "low" and kind != "unparsed":
            return ask()
        if kind == "check":
            key = node.get("value")
            if key not in FACTS or node.get("about") != APPLICANT:
                return ask()
            if not re.search(FACTS[key][1], quote):
                return ask()
        if kind == "institution_name" and verify_leaf(node, sources) == "INSTITUTION_NOT_IN_QUOTE":
            # v5.0: the school is bound to the board it was posted on, not to a sentence.
            board = [x for x in sources if "게시판" in x[:12] and _squeeze(str(node.get("value", ""))) in x]
            if board:
                node = {**node, "quote": board[0], "bound": "posted_on"}
        allowed = PROFILE.get(kind)
        if kind in PROFILE and isinstance(allowed, set) and node.get("value") not in allowed:
            return ask()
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


def _restriction_lines(body, leaf, quotes):
    """Restricting lines ("단,", "제외", "만 신청 가능") next to a leaf that no
    leaf of the tree quotes: the tree may have missed an exclusion."""
    found = []
    for line in _nearby(body, leaf.get("quote", "")).splitlines():
        if not _RESTRICTING.search(line) or _PROCEDURE.search(line):
            continue
        flat = _squeeze(line)
        if not any(q and (q in flat or flat in q) for q in quotes):
            found.append(line)
    return found


def _uncovered_restriction(body, leaf, quotes, release=None, rule=None):
    lines = _restriction_lines(body, leaf, quotes)
    if release:
        lines = [x for x in lines if not release("restricting", leaf, x, rule)]
    return bool(lines)


def _drop_termless(node):
    if "kind" in node:
        if node["kind"] == "year_in" or node.get("derived") == "year_term":
            return {"kind": "unparsed", "value": "[검증기] 학기 기준 없는 학년", "quote": node.get("quote", "")}
        return node
    return {**node, "conditions": [_drop_termless(c) for c in node["conditions"]]}


# v4.2: an exception marker endangers a failing leaf only when it can be about
# that leaf. Markers inside the leaf's own quote are modelled by the leaf. On
# other lines a marker counts when the line names the leaf's subject, or when a
# widening marker ("예외", "미적용", "지원 가능") names no subject at all.
_SUBJECT = {
    "education_level": r"학부|대학원|석사|박사|학위|학사",
    "enrollment": r"재학|휴학|졸업|수료|복학|재적|입학",
    "institution_name": r"본교|대학|학교|소속",
    "institution_type": r"대학|학교",
    "region": r"주소|거주|주민등록|관내|지역|시민|군민|도민",
    "residency_months": r"주소|거주|주민등록|관내|지역",
    "credits": r"학점|이수",
    "gpa": r"평점|성적|학점|GPA|평균",
    "gpa_robust": r"평점|성적|학점|GPA|평균",
    "score_100": r"점수|성적|평균|점",
    "percentile": r"백분위|성적|석차",
    "aid_bracket": r"구간|소득|분위",
    "age": r"세|나이|연령|출생",
    "registered_semesters": r"학기|학년",
    "citizenship": r"국적|외국인|내국인|유학생",
    "major": r"전공|학과|학부",
    "multichild": r"다자녀|자녀",
    "check": r".",
}
_CHECK_SUBJECT = {
    "guardian_residence": r"주소|거주|주민등록|관내|부모|보호자",
    "hometown_school": r"학교|졸업|출신",
    "volunteer_hours": r"봉사",
}
_WIDENING = re.compile(r"예외|미적용|면제|적용\s*(?:하지|제외|안)|제외\s*가능|도\s*(?:신청|지원)\s*가능|가능함|지원\s*가능|신청\s*가능")
_ANY_SUBJECT = re.compile("|".join(sorted(set(_SUBJECT.values()) - {"."})) + "|" + "|".join(_CHECK_SUBJECT.values()))


def _subject(leaf):
    if leaf.get("kind") == "check":
        key = leaf.get("value")
        if key in _CHECK_SUBJECT:
            return _CHECK_SUBJECT[key]
        return FACTS[key][1] if key in FACTS else r"$^"
    return _SUBJECT.get(leaf.get("kind"), r".")


def _marker_lines(body, leaf):
    quote = _squeeze(leaf.get("quote", ""))
    subject = re.compile(_subject(leaf))
    found = []
    for number, line in enumerate(_nearby(body, leaf.get("quote", "")).splitlines()):
        flat = _squeeze(line)
        if number == 0 and quote and quote in flat:
            if _MARKERS.search(flat.replace(quote, " ")):
                found.append(line)
            continue
        if not _MARKERS.search(line):
            continue
        if subject.search(line) or (_WIDENING.search(line) and not _ANY_SUBJECT.search(line)):
            found.append(line)
    return found


def _relevant_marker(body, leaf, release=None, rule=None):
    lines = _marker_lines(body, leaf)
    if release:
        lines = [x for x in lines if not release("exception", leaf, x, rule)]
    return bool(lines)


def _has_termless(node):
    if "kind" in node:
        return bool(node.get("termless"))
    return any(_has_termless(c) for c in node["conditions"])


def _jy(rule, s, favorable=False):
    first = judge(rule, s, favorable=favorable)
    if not _has_termless(rule):
        return first
    later = dict(s, year=(s.get("year") or 0) + 1)
    return first if judge(rule, later, favorable=favorable) == first else "unknown"


def decide_run(response, body, title, posted_on, s, guard_restricting=True, release=None):
    if not isinstance(response, dict) or not isinstance(response.get("rule"), dict):
        return "NEEDS_VERIFICATION", "NO_RULE"
    sources = _sources(body, title, posted_on)
    rule = prepare(response["rule"], sources)
    state = _jy(rule, s)
    leaves = _leaves(rule)
    quotes = [_squeeze(x.get("quote", "")) for x in leaves if x.get("quote")]
    if state == "met":
        if guard_restricting:
            for leaf in leaves:
                if leaf["kind"] != "unparsed" and _uncovered_restriction(body, leaf, quotes, release, rule):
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
                if mine and _institution_core(mine) in _squeeze(leaf["value"]) or _institution_core(leaf["value"]) in _squeeze(mine):
                    return "NEEDS_VERIFICATION", "INSTITUTION_NEAR_MATCH"
                continue
            if not under_any and _relevant_marker(body, leaf, release, rule):
                return "NEEDS_VERIFICATION", "EXCEPTION_MARKER:" + leaf["kind"]
        return "INELIGIBLE", "UNMET"
    if _jy(rule, s, favorable=True) == "met":
        for leaf in leaves:
            if leaf["kind"] == "unparsed" and not str(leaf.get("value", "")).startswith(SELF):
                continue
            if leaf["kind"] != "unparsed" and _uncovered_restriction(body, leaf, quotes, release, rule):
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
