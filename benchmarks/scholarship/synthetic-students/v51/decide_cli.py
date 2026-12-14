"""v5.1 판정 실행기(한 공고 × 한 학생).

입력
  --notice   공고 JSON: {"title":..., "body":..., "posted":"YYYY-MM-DD"}
  --runs     추출 응답 JSON 2개 이상(prompt-v7.md로 서로 독립 실행한 결과, {"rule": ...})
  --review   (선택) 3단계 검토 응답 JSON(review-prompt-v51.md 결과)
  --student  학생 JSON(fields.py의 PROFILE·FACTS 키, synthetic-students/code/students.py 형식)

출력: 최종 판정(ELIGIBLE / CONDITIONAL / INELIGIBLE / NEEDS_VERIFICATION),
실행별 판정·사유, 학생에게 먼저 물어볼 항목([본인확인]·수혜 이력).

예) python decide_cli.py --notice example/notice.json \
      --runs example/response-A.json example/response-B.json --student example/student.json
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage3                      # noqa: E402
from predict import prepare        # noqa: E402
from judge import open_items, leaf_state  # noqa: E402
from fields import FACTS           # noqa: E402
from predict import _leaves        # noqa: E402
from chiron.full_document_review import _sources  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--notice", required=True)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--review")
    ap.add_argument("--student", required=True)
    a = ap.parse_args(argv)
    load = lambda p: json.load(open(p, encoding="utf-8"))
    n, s = load(a.notice), load(a.student)
    runs = [load(p) for p in a.runs]
    review = load(a.review) if a.review else None
    if len(runs) < 2:
        ap.error("추출 응답은 2개 이상 필요합니다(두 실행 일치 원칙).")
    body, title, posted = n["body"], n.get("title", ""), n.get("posted", "")
    label, detail = stage3.decide3(runs, review, body, title, posted, s)
    src = _sources(body, title, posted)
    asks = []
    for r in runs:
        if isinstance(r.get("rule"), dict):
            rule = prepare(r["rule"], src)
            items = open_items(rule, s)
            # 가입 때 답하지 않은 예/아니오 항목은 fields.FACTS의 질문으로 묻는다.
            items += [FACTS[l["value"]][0] for l in _leaves(rule)
                      if l.get("kind") == "check" and l.get("value") in FACTS and leaf_state(l, s) == "unknown"]
            for item in items:
                if item not in asks:
                    asks.append(item)
    out = {"label": label, "runs": [list(x) for x in detail],
           "ask_first": asks if label in ("CONDITIONAL", "NEEDS_VERIFICATION") else []}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


if __name__ == "__main__":
    main()
