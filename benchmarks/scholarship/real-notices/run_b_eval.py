"""B(보완 추출 프롬프트) 평가를 한 번에 실행한다.

순서
1. 규칙 엔진 단독으로 개발 10건을 예측하고 추출 과제(extraction_task)를 만든다.
2. 엔진이 보완을 요청한 과제(supplement_requested=true)만 Claude에 한 번씩 보낸다.
3. 응답을 chiron.scholarship-recording/1 형식으로 저장한다(provenance=provider_api).
4. 같은 입력을 하이브리드 경로로 재생하고, 규칙 단독과 지표를 나란히 출력한다.

최종 판정은 엔진이 한다. 모델 응답은 엔진의 인용·역할·조건 대조를 통과할 때만 쓰인다.

실행(저장소 루트에서)
    pip install anthropic jsonschema
    ant auth login            # 또는 export ANTHROPIC_API_KEY=...
    python benchmarks/scholarship/real-notices/run_b_eval.py

독립 평가 20건에는 프롬프트, 모델, 설정을 고정한 뒤 정답 관리자만 실행한다.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
ROOT = BENCH.parent.parent
PROMPT_FILE = HERE / "extraction-prompt.ko.md"
PLACEHOLDER = "<<여기에 extraction_task JSON을 붙입니다>>"
# USD per 1M tokens (input, output), first-party API list price.
PRICES = {
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-opus-4-8": (5.0, 25.0),
}


def prompt_template():
    text = PROMPT_FILE.read_text(encoding="utf-8")
    match = re.search(r"```text\n(.*?)\n```", text, re.S)
    if not match or PLACEHOLDER not in match[1]:
        raise SystemExit("extraction-prompt.ko.md에서 프롬프트 본문을 찾지 못했습니다")
    return match[1]


def evaluate(*args):
    subprocess.run(
        [sys.executable, str(BENCH / "evaluate.py"), *map(str, args)], check=True, cwd=BENCH
    )


def first_json_object(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start = text.find("{")
    if start < 0:
        raise ValueError("JSON 객체가 없습니다")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    return obj


def ask(client, model, effort, template, task):
    body = template.replace(PLACEHOLDER, json.dumps(task, ensure_ascii=False, sort_keys=True))
    response = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        output_config={"effort": effort},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": body}],
    )
    usage = response.usage
    if response.stop_reason == "refusal":
        return None, usage, response.model, "REFUSAL"
    text = "".join(b.text for b in response.content if b.type == "text")
    try:
        return first_json_object(text), usage, response.model, None
    except ValueError as error:
        return None, usage, response.model, f"UNPARSEABLE: {error}"


def summary(score_path):
    out = subprocess.run(
        [sys.executable, str(HERE / "team_metrics.py"), str(score_path)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return json.loads(out)


def rule_metrics(predictions, gold):
    out = subprocess.run(
        [
            sys.executable,
            str(HERE / "rule_metrics.py"),
            "--predictions",
            str(predictions),
            "--gold",
            str(gold),
            "--summary",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return json.loads(out)


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--input", default=HERE / "development.real.inputs.json", type=Path)
    ap.add_argument("--gold", default=HERE / "development.real.gold.json", type=Path)
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--out", default=HERE / "b-eval-out", type=Path)
    ap.add_argument("--dry-run", action="store_true", help="모델을 부르지 않고 보낼 과제 수만 확인")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    tag = f"b-{a.model}-{a.effort}"
    paths = {
        k: a.out / f"{tag}.{k}.json"
        for k in ("rules", "rules-score", "recording", "hybrid", "hybrid-score")
    }
    for p in paths.values():
        p.unlink(missing_ok=True)

    evaluate(
        "predict",
        "--input",
        a.input,
        "--experiment-id",
        f"{tag}-rules",
        "--engine-root",
        ROOT,
        "--method",
        "rules",
        "--emit-tasks",
        "--output",
        paths["rules"],
    )
    rules = json.loads(paths["rules"].read_text(encoding="utf-8"))
    tasks = {
        key: rec["extraction_task"]
        for key, rec in rules["records"].items()
        if rec["extraction_task"]["supplement_requested"]
        and rec["extraction_task"]["next_action"] == "ANALYZE_BOUND_EXCERPTS"
    }
    print(f"보완 요청 과제: {len(tasks)}/{len(rules['records'])}건")
    if a.dry_run:
        return

    import anthropic  # noqa: PLC0415

    client = anthropic.Anthropic()
    template = prompt_template()
    totals = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0}
    served, problems, records = set(), {}, {}
    for key, rec in rules["records"].items():
        records[key] = {"official_url": rec["official_url"], "proposal": None}
        if key not in tasks:
            continue
        proposal, usage, model_used, problem = ask(client, a.model, a.effort, template, tasks[key])
        totals["model_calls"] += 1
        totals["input_tokens"] += usage.input_tokens
        totals["output_tokens"] += usage.output_tokens
        served.add(model_used)
        if problem:
            problems[key] = problem
        records[key]["proposal"] = proposal
        print(f"  {key}: {problem or 'OK'}")
    price = PRICES.get(a.model)
    cost = None
    if price and served == {a.model}:
        cost = round(
            (totals["input_tokens"] * price[0] + totals["output_tokens"] * price[1]) / 1e6, 4
        )
    digest = hashlib.sha256(a.input.read_bytes()).hexdigest()
    recording = {
        "schema": "chiron.scholarship-recording/1",
        "input_sha256": digest,
        "provenance": "provider_api",
        "model": a.model if served <= {a.model} else ",".join(sorted(served)),
        "settings": {
            "effort": a.effort,
            "max_tokens": 16000,
            "fallbacks": "default",
            "problems": problems,
        },
        "prompt_sha256": hashlib.sha256(template.encode("utf-8")).hexdigest(),
        "usage": {**totals, "cost_usd": cost},
        "records": records,
    }
    paths["recording"].write_text(
        json.dumps(recording, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    evaluate(
        "predict",
        "--input",
        a.input,
        "--experiment-id",
        f"{tag}-hybrid",
        "--engine-root",
        ROOT,
        "--method",
        "hybrid",
        "--recording",
        paths["recording"],
        "--output",
        paths["hybrid"],
    )
    for name in ("rules", "hybrid"):
        evaluate(
            "score",
            "--predictions",
            paths[name],
            "--gold",
            a.gold,
            "--input",
            a.input,
            "--output",
            paths[f"{name}-score"],
        )
    hybrid = json.loads(paths["hybrid"].read_text(encoding="utf-8"))
    reviews = {}
    for rec in hybrid["records"].values():
        status = rec.get("proposal_review")
        if status:
            reviews[status] = reviews.get(status, 0) + 1
    left, right = summary(paths["rules-score"]), summary(paths["hybrid-score"])
    print("\n지표                     규칙 단독        하이브리드(B)")
    for metric in (
        "decision_accuracy",
        "condition_omission_rate",
        "rule_not_returned_rate",
        "false_eligible_rate",
        "eligible_missed_rate",
    ):
        fmt = lambda r: f"{r['numerator']}/{r['denominator']}"  # noqa: E731
        print(f"{metric:<24} {fmt(left[metric]):<16} {fmt(right[metric])}")
    rule_left = rule_metrics(paths["rules"], a.gold)
    rule_right = rule_metrics(paths["hybrid"], a.gold)
    for metric in (
        "supported_condition_omission_rate",
        "unsupported_condition_ratio",
        "condition_value_match_rate",
        "structure_match_rate",
        "operator_match_rate",
    ):
        fmt = lambda r: f"{r['numerator']}/{r['denominator']}"  # noqa: E731
        print(f"{metric:<34} {fmt(rule_left[metric]):<16} {fmt(rule_right[metric])}")
    print(f"\n엔진의 제안 검토 결과: {reviews}")
    print(
        f"모델 호출 {totals['model_calls']}회, 입력 {totals['input_tokens']} / 출력 {totals['output_tokens']} 토큰, "
        f"비용 USD {cost}"
    )
    print(f"결과 파일: {a.out}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory():
        main()
