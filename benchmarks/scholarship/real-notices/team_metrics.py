"""evaluate.py score 결과에서 팀 합의용 핵심 지표 4개를 뽑는다.

evaluate.py와 metrics.py는 바꾸지 않는다. 이미 집계된 값만 다시 묶는다.

python benchmarks/scholarship/real-notices/team_metrics.py score.json
"""

import json
import sys


def ratio(n, d):
    return {"numerator": n, "denominator": d, "ratio": round(n / d, 4) if d else None}


def main(path):
    with open(path, encoding="utf-8") as f:
        s = json.load(f)
    e, safety = s["eligibility"], s["diagnostics_rc3"]["decisions"]
    rule = s["diagnostics_rc3"]["fields"].get("required_rule", {})
    rule_totals = s["fields"].get("required_rule", {})
    expected = rule.get("logical_leaves_expected", 0)
    matched = rule.get("logical_leaves_matching_path", 0)
    non_eligible = safety.get("ineligible_expected", 0) + safety.get("unknown_expected", 0)
    wrong_eligible = e.get("false_eligible", 0) + safety.get("unknown_marked_eligible", 0)
    out = {
        "notice_count": s["notice_count"],
        "decision_accuracy": ratio(e.get("correct", 0), e.get("cases", 0)),
        # 조건 누락률: 정답 조건식의 하위 조건(리프) 중 같은 논리 경로·같은 값으로 돌려받지 못한 비율
        "condition_omission_rate": ratio(expected - matched, expected),
        # 조건식 자체를 돌려주지 않은 공고 비율
        "rule_not_returned_rate": ratio(
            rule_totals.get("applicable", 0) - rule_totals.get("applicable_returned", 0),
            rule_totals.get("applicable", 0),
        ),
        # 잘못된 지원 가능 판정: 정답이 적격이 아닌 쌍(부적격+확인필요+근거충돌)을 적격으로 답한 비율
        "false_eligible_rate": ratio(wrong_eligible, non_eligible),
        # 기존 엄격 정의(정답 부적격만 분모)도 함께 남김
        "false_eligible_strict": ratio(e.get("false_eligible", 0), safety.get("ineligible_expected", 0)),
        "eligible_missed_rate": ratio(e.get("eligible_missed", 0), e.get("eligible_expected", 0)),
        "scope": s.get("scope"),
        "partition": s.get("partition"),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
