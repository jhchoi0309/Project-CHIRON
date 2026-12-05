"""LLM 조건 제안을 '검토 후보'로 검증한다(방법 1). 판정은 하지 않는다.

진형님 답변(2026-12-04): LLM 제안은 원문 대조와 논리 구조 검증을 통과해도 검토 후보일 뿐이며,
충분히 검증되지 않은 제안으로 지원 가능·불가를 확정하지 않는다. 이 도구는 엔진을 바꾸지 않고
기록(recording)만 읽어 후보별 검증 결과와, 정답이 있으면 검증 통과 후보의 정확도를 낸다.

검증 항목 (unparsed가 아닌 단일 조건마다)
1. supported : 엔진 validate_rule을 통과하는 지원 종류
2. grounded  : 조건 속 숫자(value, scale)와 학기·기준일의 연도가 그 문장 인용(quote)에 글자 그대로 있음
3. agreed    : 두 번째 기록이 있으면 같은 문장에서 같은 조건을 냈음(별도 호출 2회 일치)

python candidate_verifier.py --recording r1.json [--recording2 r2.json]
                             [--gold gold.json] [--engine-root ../../..]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def leaves(tree):
    if not isinstance(tree, dict):
        return []
    if "kind" in tree:
        return [tree]
    return [x for c in tree.get("conditions") or [] for x in leaves(c)]


def key(leaf):
    return json.dumps(leaf, sort_keys=True, ensure_ascii=False)


def squash(text):
    return re.sub(r"\s+", "", text or "")


def numbers(leaf):
    out = []
    values = leaf.get("value")
    for v in values if isinstance(values, list) else [values]:
        if (
            isinstance(v, (int, float))
            and not isinstance(v, bool)
            or (isinstance(v, str) and re.fullmatch(r"\d+(\.\d+)?", v))
        ):
            out.append(str(v))
    if "scale" in leaf:
        out.append(str(leaf["scale"]))
    for k in ("term", "as_of"):
        if k in leaf:
            out.append(str(leaf[k])[:4])
    return out


def grounded(leaf, quote):
    q = squash(quote)
    missing = [n for n in numbers(leaf) if n not in q and n.rstrip("0").rstrip(".") not in q]
    return not missing, missing


def claims(recording):
    out = {}
    for notice, rec in recording["records"].items():
        for claim in (rec.get("proposal") or {}).get("claims", []):
            out[(notice, claim["segment_id"])] = claim
    return out


def verify(rec1, rec2=None, gold=None, validate=None):
    first, second = claims(rec1), claims(rec2) if rec2 else None
    gold_leaves = {}
    for case in (gold or {}).get("cases", []):
        rule = case["fields"].get("required_rule")
        if rule:
            gold_leaves[case["id"]] = Counter(key(x) for x in leaves(rule["value"]))
    totals, reasons, rows = Counter(), Counter(), []
    for (notice, segment), claim in sorted(first.items()):
        other = second.get((notice, segment)) if second is not None else None
        other_keys = {key(x) for x in leaves(other["rule"])} if other else set()
        for leaf in leaves(claim["rule"]):
            if leaf.get("kind") == "unparsed":
                totals["unparsed"] += 1
                continue
            totals["candidates"] += 1
            problems = []
            if validate:
                try:
                    validate(leaf)
                except (TypeError, ValueError, KeyError):
                    problems.append("unsupported")
            ok, missing = grounded(leaf, claim["quote"])
            if not ok:
                problems.append("not_in_quote:" + ",".join(missing))
            if second is not None and key(leaf) not in other_keys:
                problems.append("runs_disagree")
            verified = not problems
            totals["verified"] += verified
            for p in problems:
                reasons[p.split(":")[0]] += 1
            in_gold = None
            if notice in gold_leaves:
                in_gold = gold_leaves[notice][key(leaf)] > 0
                group = "verified" if verified else "rejected"
                totals[f"{group}_scored"] += 1
                totals[f"{group}_in_gold"] += in_gold
            rows.append(
                {
                    "notice": notice,
                    "segment_id": segment,
                    "role": claim["role"],
                    "candidate": leaf,
                    "status": "CANDIDATE_VERIFIED" if verified else "CANDIDATE_REJECTED",
                    "problems": problems,
                    "matches_gold_leaf": in_gold,
                }
            )

    def r(n, d):
        return {"numerator": n, "denominator": d, "ratio": round(n / d, 4) if d else None}

    return {
        "note": "검토 후보 검증 결과일 뿐 판정이 아니다. 검증 통과 후보도 지원 가능·불가를 확정하지 않는다.",
        "two_runs": second is not None,
        "candidates": totals["candidates"],
        "unparsed_leaves": totals["unparsed"],
        "verified_rate": r(totals["verified"], totals["candidates"]),
        "rejection_reasons": dict(reasons),
        "verified_precision_vs_gold": r(totals["verified_in_gold"], totals["verified_scored"]),
        "rejected_precision_vs_gold": r(totals["rejected_in_gold"], totals["rejected_scored"]),
        "rows": rows,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--recording", required=True, type=Path)
    ap.add_argument("--recording2", type=Path)
    ap.add_argument("--gold", type=Path)
    ap.add_argument("--engine-root", type=Path, default=HERE.parent.parent.parent)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args(argv)
    sys.path.insert(0, str(a.engine_root / "src"))
    from chiron.eligibility import validate_rule  # noqa: PLC0415

    load = lambda p: json.loads(p.read_text(encoding="utf-8")) if p else None  # noqa: E731
    out = verify(load(a.recording), load(a.recording2), load(a.gold), validate_rule)
    if a.summary:
        out.pop("rows")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
