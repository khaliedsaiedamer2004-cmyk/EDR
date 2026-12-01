"""Phase 06.11 - Experimental evaluation.

Produces quantitative, reproducible coverage metrics:

1. Dataset coverage - fraction of loaded events the rule set observes.
2. Ground-truth rule coverage - of the benign controlled-activity classes in
   the Phase 05 ground truth, how many have at least one matching detection
   rule. This measures which telemetry classes the current rule set observes;
   it is NOT a measure of attack-detection accuracy. All ground-truth
   activities are benign.
"""

from collections import Counter

# Ground-truth abbreviations -> normalized dataset source values.
SOURCE_ALIASES = {
    "Sysmon": "Sysmon",
    "Security": "Windows Security",
}


def rule_trigger_tokens(rules):
    """Set of (source, event_id) a rule set can trigger on (from equals conds)."""
    tokens = set()
    for rule in rules:
        source = None
        event_id = None
        for condition in rule.get("conditions", []):
            if condition.get("operator") == "equals":
                if condition.get("field") == "source":
                    source = condition.get("value")
                elif condition.get("field") == "event_id":
                    event_id = condition.get("value")
        if source is not None and event_id is not None:
            tokens.add((source, event_id))
    return tokens


def parse_expected(expected_str):
    """'Sysmon:1;Security:4688' -> {('Sysmon',1),('Windows Security',4688)}."""
    tokens = set()
    for part in str(expected_str).split(";"):
        part = part.strip()
        if not part or ":" not in part:
            continue
        src, eid = part.rsplit(":", 1)
        source = SOURCE_ALIASES.get(src.strip(), src.strip())
        try:
            tokens.add((source, int(eid)))
        except ValueError:
            continue
    return tokens


def dataset_coverage(events, matches):
    unique_matched = {
        (m["hostname"], m["channel"], m["record_id"]) for m in matches
    }
    total = len(events)
    return {
        "total_events": total,
        "unique_matched_events": len(unique_matched),
        "match_rate": round(len(unique_matched) / total, 4) if total else None,
        "matches_total": len(matches),
        "per_rule": dict(Counter(m["rule_id"] for m in matches)),
        "per_category": dict(Counter(m["category"] for m in matches)),
    }


def ground_truth_coverage(ground_truth, rules):
    tokens = rule_trigger_tokens(rules)
    per_case = []
    covered = 0
    for case in ground_truth:
        expected = parse_expected(case.get("ExpectedEvents", ""))
        hit = sorted(f"{s}:{e}" for (s, e) in (expected & tokens))
        is_covered = bool(hit)
        covered += is_covered
        per_case.append({
            "test_id": case.get("TestId"),
            "activity": case.get("Activity"),
            "classification": case.get("Classification"),
            "expected_events": case.get("ExpectedEvents"),
            "rule_covered": is_covered,
            "covered_by_tokens": hit,
        })
    total = len(ground_truth)
    return {
        "ground_truth_cases": total,
        "cases_with_rule_coverage": covered,
        "coverage_ratio": round(covered / total, 4) if total else None,
        "per_case": per_case,
        "note": (
            "Coverage = benign activity classes that have a matching rule. "
            "Not an attack-detection rate; all activities are benign."
        ),
    }


def evaluate(events, matches, rules, ground_truth):
    return {
        "report_type": "edr_experimental_evaluation",
        "dataset_coverage": dataset_coverage(events, matches),
        "ground_truth_coverage": ground_truth_coverage(ground_truth, rules),
    }


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    from edr.core.event_loader import load_events
    from edr.rules.rule_engine import load_rules, evaluate_events

    parser = argparse.ArgumentParser(
        description="Project 25 EDR Experimental Evaluation"
    )
    parser.add_argument("dataset")
    parser.add_argument("--rules", default="config/edr/rules.json")
    parser.add_argument("--ground-truth", default="datasets/windows/ground-truth.json")
    parser.add_argument("--out")
    args = parser.parse_args()

    result = load_events(args.dataset)
    if not result["events"]:
        raise SystemExit("No valid events")
    rules = load_rules(args.rules)
    matches = evaluate_events(result["events"], rules)
    ground_truth = json.loads(
        Path(args.ground_truth).read_text(encoding="utf-8-sig")
    )

    report = evaluate(result["events"], matches, rules, ground_truth)
    text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")

    print("=" * 50)
    print("PROJECT 25 - EDR EXPERIMENTAL EVALUATION")
    print("=" * 50)
    print(text)
    print("\nFINAL STATUS: COMPLETED")
