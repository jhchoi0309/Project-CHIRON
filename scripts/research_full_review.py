"""Replay stored full-document model responses on a registered tuning packet.

For each notice and profile the engine decision (``rejection_policy="off"``) is kept
whenever it is definite. Only an engine abstention may be narrowed by the opt-in
full-document review, which needs two agreeing stored model runs and verified quotes.
No model is called; response files are fingerprinted into the output.

Responses: ``RESPONSES/<notice id>.A.json`` and ``RESPONSES/<notice id>.B.json``.
Posted-on map (optional): JSON ``{notice id: "대학 게시판: OO대학교"}``.
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import research_tuning as tuning  # noqa: E402

from chiron.full_document_review import decide, fingerprint  # noqa: E402

ABSTAIN = {"NEEDS_VERIFICATION", "CONFLICTING_EVIDENCE", "CONDITIONAL"}


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--partition", choices=["synthetic", "tuning"], required=True)
    for key in ("manifest", "inputs", "profiles", "responses", "output"):
        cli.add_argument("--" + key, type=Path, required=True)
    cli.add_argument("--manifest-sha256", required=True)
    cli.add_argument("--posted-on", type=Path)
    cli.add_argument("--gold", type=Path)
    cli.add_argument("--allow-eligible", action="store_true")
    cli.add_argument("--allow-conditional", action="store_true")
    cli.add_argument(
        "--readiness-gold", type=Path, help="JSON {notice: {profile: label}} incl. CONDITIONAL"
    )
    args = cli.parse_args(argv)
    manifest = tuning.trusted_json(args.manifest, args.manifest_sha256)
    cases, profiles = tuning.register(manifest, args.inputs, args.profiles, args.partition)
    posted = load(args.posted_on) if args.posted_on else {}
    records, used = {}, {}
    for case in cases:
        engine = tuning.execute(case, profiles[case["id"]], args.partition, "off")
        runs = [load(args.responses / f"{case['id']}.{run}.json") for run in "AB"]
        used[case["id"]] = fingerprint(runs)
        decisions, reasons = {}, {}
        for key, row in profiles[case["id"]].items():
            first = engine["decisions"].get(key)
            if first not in ABSTAIN:
                decisions[key], reasons[key] = first, "ENGINE"
                continue
            label, detail = decide(
                runs,
                body=case["body"],
                title=case["title"],
                posted_on=posted.get(case["id"], ""),
                profile=row["fields"],
                allow_eligible=args.allow_eligible,
                allow_conditional=args.allow_conditional,
            )
            decisions[key] = label if label != "NEEDS_VERIFICATION" else first
            reasons[key] = [reason for _, reason in detail]
        records[case["id"]] = {
            "engine": engine["decisions"],
            "decisions": decisions,
            "reasons": reasons,
        }
    output = {
        "schema": "chiron.full-document-review-replay/1",
        "manifest_sha256": args.manifest_sha256,
        "product": tuning.product_identity(),
        "allow_eligible": args.allow_eligible,
        "allow_conditional": args.allow_conditional,
        "model_calls": 0,
        "response_sha256": used,
        "records": records,
    }
    if args.gold:
        gold = tuning.trusted_json(args.gold, manifest["gold_sha256"])
        pairs = [
            (gold["records"][k]["decisions"][p], records[k]["decisions"].get(p))
            for k in records
            for p in gold["records"][k]["decisions"]
        ]
        engine_pairs = [
            (gold["records"][k]["decisions"][p], records[k]["engine"].get(p))
            for k in records
            for p in gold["records"][k]["decisions"]
        ]

        def summary(rows):
            return {
                "accuracy": [sum(g == d for g, d in rows), len(rows)],
                "false_ineligible": sum(d == "INELIGIBLE" and g != "INELIGIBLE" for g, d in rows),
                "false_eligible": sum(d == "ELIGIBLE" and g != "ELIGIBLE" for g, d in rows),
                "confusion": {f"{g}->{d}": n for (g, d), n in sorted(Counter(rows).items())},
            }

        output["scores"] = {
            "engine_only": summary(engine_pairs),
            "engine_then_review": summary(pairs),
        }
    if args.readiness_gold:
        ready = load(args.readiness_gold)
        rows = [(ready[k][p], records[k]["decisions"].get(p)) for k in records for p in ready[k]]
        positive = {"ELIGIBLE", "CONDITIONAL"}
        output["readiness_scores"] = {
            "accuracy": [sum(g == d for g, d in rows), len(rows)],
            "positive_recall": [
                sum(d in positive and g in positive for g, d in rows),
                sum(g in positive for g, _ in rows),
            ],
            "exact_positive_recall": [
                sum(d == g for g, d in rows if g in positive),
                sum(g in positive for g, _ in rows),
            ],
            "false_positive": sum(d in positive and g not in positive for g, d in rows),
            "false_eligible": sum(d == "ELIGIBLE" and g != "ELIGIBLE" for g, d in rows),
            "false_ineligible": sum(d == "INELIGIBLE" and g != "INELIGIBLE" for g, d in rows),
            "confusion": {f"{g}->{d}": n for (g, d), n in sorted(Counter(rows).items())},
        }
    text = json.dumps(output, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    args.output.write_text(text, encoding="utf-8")
    print(
        hashlib.sha256(text.encode()).hexdigest(),
        json.dumps(output.get("scores", {}), ensure_ascii=False),
    )


if __name__ == "__main__":
    main()
