"""자격 조건식(required_rule)을 조건 단위로 채점하는 보조 지표 4개.

진형님 PR 21 답변(2026-12-04)에서 요청한 지표다. evaluate.py와 metrics.py는 바꾸지 않고,
예측 파일과 정답 파일만 읽어 다시 계산한다. 기존 조건 누락률(unparsed 포함)은
team_metrics.py에 그대로 남아 있다.

지표
1. supported_condition_omission_rate
   엔진이 판정할 수 있는 조건(kind가 unparsed가 아닌 정답 리프) 중
   같은 논리 경로(all/any/not 계층)·같은 값으로 돌려받지 못한 비율.
2. unsupported_condition_ratio
   정답 리프 중 unparsed 비율. 공고 문장이 지금 스키마로 표현되지 않는 정도다.
   예측 쪽 unparsed 비율(predicted_unparsed_ratio)도 함께 낸다.
3. condition_value_match_rate
   정답의 지원 조건 리프 중, 예측에 같은 종류(kind와 기간 등 값 이외 속성이 같음)의
   조건이 있는 것만 분모로 두고, 그중 연산자·값까지 같은 비율. by_kind로 종류별도 낸다.
   "찾기는 했는데 값이 틀린" 경우를 누락과 구분하기 위한 지표다.
4. structure_match_rate / operator_match_rate
   structure: 리프 내용을 지우고 all/any/not 뼈대만 비교해 공고 단위로 같은 비율.
   operator: 같은 상위 경로에 같은 연산자 노드가 있는 비율(노드 단위).

정답에 조건식이 없는 공고는 모든 지표에서 뺀다. 예측이 조건식을 돌려주지 않은 공고는
정답 리프 전부를 누락으로, 뼈대는 불일치로 센다.

python benchmarks/scholarship/real-notices/rule_metrics.py --predictions p.json --gold g.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from metrics import canonical, leaves  # noqa: E402

UNSUPPORTED = "unparsed"
VALUE_KEYS = {"op", "value"}


def ratio(n, d):
    return {"numerator": n, "denominator": d, "ratio": round(n / d, 4) if d else None}


def _leaf(entry):
    """leaves()가 돌려준 (경로, json) 키를 (경로, dict)로 푼다."""
    path, text = entry
    return path, json.loads(text)


def kind_key(leaf):
    return json.dumps(
        {k: v for k, v in leaf.items() if k not in VALUE_KEYS}, sort_keys=True, ensure_ascii=False
    )


def skeleton(tree):
    if not isinstance(tree, dict) or "kind" in tree:
        return "*"
    children = [skeleton(c) for c in tree.get("conditions") or []]
    if tree.get("operator") in {"all", "any"}:
        children.sort()
    return f"{tree.get('operator')}({','.join(children)})"


def operators(tree, ancestors=()):
    if not isinstance(tree, dict) or "kind" in tree:
        return Counter()
    op = tree.get("operator")
    found = Counter({(ancestors, op): 1})
    for child in tree.get("conditions") or []:
        found.update(operators(child, (*ancestors, op)))
    return found


def rule_value(record):
    field = (record or {}).get("fields", {}).get("required_rule")
    if not field:
        return None
    value = field["value"]
    if isinstance(
        value, str
    ):  # 엔진은 조건식을 JSON 문자열로 낸다(evaluate._comparable과 같게 푼다)
        try:
            decoded = json.loads(value)
            value = decoded if isinstance(decoded, dict) else value
        except ValueError:
            pass
    return canonical(value, "required_rule") if isinstance(value, dict) else None


def score(predictions, gold):
    records = predictions["records"]
    t = Counter()
    by_kind = defaultdict(Counter)
    per_notice = {}
    for case in gold["cases"]:
        wanted = case["fields"].get("required_rule")
        if not wanted:
            continue
        expected = canonical(wanted["value"], "required_rule")
        got = rule_value(records.get(case["id"]))
        target, output = leaves(expected), leaves(got)
        matched = target & output

        exp_leaves = [(_leaf(e), n) for e, n in target.items()]
        sup_expected = sum(n for (_, leaf), n in exp_leaves if leaf["kind"] != UNSUPPORTED)
        sup_matched = sum(n for e, n in matched.items() if _leaf(e)[1]["kind"] != UNSUPPORTED)
        unsup_expected = target.total() - sup_expected
        unsup_returned = sum(n for e, n in output.items() if _leaf(e)[1]["kind"] == UNSUPPORTED)

        # 값 일치: 경로와 무관하게 같은 종류끼리 짝짓는다(경로 차이는 4번 지표가 본다).
        want_by_key, got_by_key = defaultdict(Counter), defaultdict(Counter)
        for (_, leaf), n in exp_leaves:
            if leaf["kind"] != UNSUPPORTED:
                want_by_key[kind_key(leaf)][json.dumps(leaf, sort_keys=True)] += n
        for e, n in output.items():
            leaf = _leaf(e)[1]
            if leaf["kind"] != UNSUPPORTED:
                got_by_key[kind_key(leaf)][json.dumps(leaf, sort_keys=True)] += n
        value_found = value_same = 0
        for key, wants in want_by_key.items():
            kind = json.loads(key)["kind"]
            gots = got_by_key.get(key, Counter())
            found = min(wants.total(), gots.total())
            same = (wants & gots).total()
            value_found += found
            value_same += same
            by_kind[kind]["expected"] += wants.total()
            by_kind[kind]["found"] += found
            by_kind[kind]["value_same"] += same

        same_shape = got is not None and skeleton(expected) == skeleton(got)
        ops_expected, ops_returned = operators(expected), operators(got)

        t["notices"] += 1
        t["leaves_expected"] += target.total()
        t["leaves_returned"] += output.total()
        t["supported_expected"] += sup_expected
        t["supported_matched"] += sup_matched
        t["unsupported_expected"] += unsup_expected
        t["unsupported_returned"] += unsup_returned
        t["value_found"] += value_found
        t["value_same"] += value_same
        t["structure_same"] += same_shape
        t["operators_expected"] += ops_expected.total()
        t["operators_matched"] += (ops_expected & ops_returned).total()
        per_notice[case["id"]] = {
            "rule_returned": got is not None,
            "supported_matched": f"{sup_matched}/{sup_expected}",
            "unsupported_in_gold": unsup_expected,
            "value_same": f"{value_same}/{value_found}",
            "structure_same": same_shape,
            "gold_structure": skeleton(expected),
            "predicted_structure": None if got is None else skeleton(got),
        }

    return {
        "notice_count": t["notices"],
        "supported_condition_omission_rate": ratio(
            t["supported_expected"] - t["supported_matched"], t["supported_expected"]
        ),
        "unsupported_condition_ratio": ratio(t["unsupported_expected"], t["leaves_expected"]),
        "predicted_unparsed_ratio": ratio(t["unsupported_returned"], t["leaves_returned"]),
        "condition_value_match_rate": ratio(t["value_same"], t["value_found"]),
        "condition_value_by_kind": {
            kind: {
                "expected": c["expected"],
                "found": c["found"],
                "value_match": ratio(c["value_same"], c["found"]),
            }
            for kind, c in sorted(by_kind.items())
        },
        "structure_match_rate": ratio(t["structure_same"], t["notices"]),
        "operator_match_rate": ratio(t["operators_matched"], t["operators_expected"]),
        "per_notice": per_notice,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--predictions", required=True, type=Path)
    ap.add_argument("--gold", required=True, type=Path)
    ap.add_argument("--summary", action="store_true", help="공고별 내역 없이 합계만 출력")
    a = ap.parse_args(argv)
    out = score(
        json.loads(a.predictions.read_text(encoding="utf-8")),
        json.loads(a.gold.read_text(encoding="utf-8")),
    )
    if a.summary:
        out.pop("per_notice")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
