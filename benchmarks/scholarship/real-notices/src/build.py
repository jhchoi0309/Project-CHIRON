"""장학 공고 정답지 빌더 (작성: Claude, 검수: 정해담).

케이스 원본(cases_dev.py, cases_holdout.py)에서 CHIRON 형식의
inputs.json(공개 입력)과 gold.json(chiron.scholarship-gold/1)을 만든다.

- 인용(quote)은 본문에서 해당 문구가 들어 있는 줄 전체, 위치(locator)는 "text line N"(1부터).
- 판정(decisions)은 사람이 작성한 조건식(required_rule)과 완전성(requirements_complete)에
  이 파일의 독립 3값 논리 평가기를 적용해 산출한다. 엔진 코드는 조건식 문법 검사에만 쓴다.
  케이스의 decision_overrides가 있으면 그 값을 우선한다(사람 판단).

사용: python build.py --partition development --out-dir OUT [--engine-root REPO]
"""

import argparse
import hashlib
import json
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from profiles import PROFILES  # noqa: E402

UNKNOWN = None


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def find_line(body, needle):
    lines = body.split("\n")
    hits = [i for i, line in enumerate(lines) if needle in line]
    if len(hits) != 1:
        raise ValueError(f"quote needle must match exactly one line ({len(hits)}): {needle!r}")
    i = hits[0]
    return lines[i].strip(), f"text line {i + 1}"


# ---------- 독립 평가기 (엔진 코드와 별도로 작성) ----------

def leaf(node, p):
    kind, value = node["kind"], node["value"]
    fin = p.get("financial_context", {})
    if kind == "enrollment":
        return None if "enrollment" not in p else p["enrollment"] == value
    if kind == "education_level":
        return None if "education_level" not in p else p["education_level"] == value
    if kind == "year_in":
        return None if "year" not in p else p["year"] in value
    if kind == "major":
        return None if "major" not in p else norm(p["major"]) == norm(value)
    if kind in ("multichild", "work_available"):
        return None if kind not in fin else fin[kind] is value
    if kind == "region":
        res = fin.get("residence")
        if not res:
            return None
        if node.get("basis") and res.get("basis") != node["basis"]:
            return None
        return norm(res["region"]) == norm(value)
    if kind in ("gpa", "credits", "aid_bracket"):
        actual = None
        if kind == "gpa":
            row = fin.get("gpa", {}).get(node.get("period"))
            if row and "scale" in node and float(row["scale"]) == float(node["scale"]):
                actual = float(row["value"])
        elif kind == "credits":
            actual = fin.get("credits", {}).get(node.get("period"))
        else:
            row = fin.get("aid_bracket")
            if row and node.get("term") and row["term"] == node["term"]:
                actual = row["value"]
        if actual is None:
            return None
        op = node["op"]
        v = [float(x) for x in value] if op == "between" else float(value)
        return {
            "eq": lambda: actual == v,
            "gt": lambda: actual > v,
            "gte": lambda: actual >= v,
            "lt": lambda: actual < v,
            "lte": lambda: actual <= v,
            "between": lambda: v[0] <= actual <= v[1],
        }[op]()
    return None  # unparsed 등 프로필로 확인할 수 없는 조건


def evaluate(node, p):
    if "kind" in node:
        return leaf(node, p)
    results = [evaluate(c, p) for c in node["conditions"]]
    op = node["operator"]
    if op == "not":
        r = results[0]
        return None if r is None else not r
    if op == "all":
        if any(r is False for r in results):
            return False
        return None if any(r is None for r in results) else True
    if any(r is True for r in results):
        return True
    return None if any(r is None for r in results) else False


def decide(case, p):
    rule = case.get("rule")
    if case.get("not_applicable"):
        return "NOT_APPLICABLE"
    if case.get("conflict"):
        return "CONFLICTING_EVIDENCE"
    if rule is None:
        return "NEEDS_VERIFICATION"
    r = evaluate(rule, p)
    if r is False:
        return "INELIGIBLE"
    if r is True and case["complete"]:
        return "ELIGIBLE"
    return "NEEDS_VERIFICATION"


# ---------- 빌드 ----------

def field(body, needle, value, attachment=None):
    quote, locator = find_line(body, needle)
    out = {"value": value, "quote": quote, "locator": locator}
    if attachment:
        out["attachment"] = attachment
    return out


def build(cases, partition, engine_root=None):
    validate_rule = None
    if engine_root:
        sys.path.insert(0, str(Path(engine_root) / "src"))
        from chiron.eligibility import validate_rule  # noqa: PLC0415
    inputs, gold, review = [], [], []
    for c in cases:
        body = c["body"].strip("\n")
        inputs.append({
            "id": c["id"],
            "official_url": c["url"],
            "title": c["title"],
            "body": body,
            "content_type": "text/plain",
        })
        f = {}
        if c.get("eligibility"):
            f["eligibility"] = field(body, c["eligibility"][0], c["eligibility"][1])
        if c.get("rule") is not None:
            if validate_rule:
                validate_rule(c["rule"])
            f["required_rule"] = field(body, c["rule_quote"], c["rule"])
        if "deadline" in c:
            d = c["deadline"]
            f["deadline_at"] = None if d is None else field(body, d[0], d[1])
        if "complete" in c:
            f["requirements_complete"] = field(body, c["complete_quote"], c["complete"])
        if "hourly_wage" in c:
            w = c["hourly_wage"]
            f["hourly_wage"] = None if w is None else field(body, w[0], w[1])
        decisions = {name: decide(c, p) for name, p in PROFILES.items()}
        decisions.update(c.get("decision_overrides", {}))
        gold.append({"id": c["id"], "official_url": c["url"], "fields": f, "decisions": decisions})
        for item in c.get("review", []):
            review.append({"id": c["id"], **item})
    inp = {"cases": inputs, "synthetic_profiles": PROFILES}
    g = {"schema": "chiron.scholarship-gold/1", "partition": partition, "cases": gold}
    return inp, g, review


def dump(obj, path):
    data = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    path.write_text(data, encoding="utf-8")
    return hashlib.sha256(data.encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--partition", choices=["development", "independent"], required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--engine-root")
    a = ap.parse_args()
    if a.partition == "development":
        from cases_dev import CASES  # noqa: PLC0415
    else:
        from cases_holdout import CASES  # noqa: PLC0415
    inp, g, review = build(CASES, a.partition, a.engine_root)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = "development" if a.partition == "development" else "independent"
    s_in = dump(inp, out / f"{stem}.real.inputs.json")
    s_gold = dump(g, out / f"{stem}.real.gold.json")
    dump(review, out / f"{stem}.review.json")
    counts = {}
    for case in g["cases"]:
        for v in case["decisions"].values():
            counts[v] = counts.get(v, 0) + 1
    print(json.dumps({"cases": len(g["cases"]), "input_sha256": s_in, "gold_sha256": s_gold,
                      "decision_counts": counts, "review_items": len(review)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
