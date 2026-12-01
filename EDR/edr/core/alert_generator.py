"""Phase 06.6 - Structured alert / finding generation.

Transforms rule-engine matches into structured, JSON-serialisable findings.

Design rule (owner requirement): deterministic alert identity is separated from
runtime metadata. ``finding_id`` is a stable hash of the rule and the event it
matched, so the same input always yields the same identity. Volatile data such
as ``generated_at`` lives in a clearly labelled ``runtime`` block and never
participates in identity. A rule match is an observation for review, not a
confirmed attack.
"""

import json
import hashlib
from datetime import datetime, timezone

from edr.core.event_loader import load_events
from edr.core.severity import severity_distribution, severity_rank
from edr.rules.rule_engine import load_rules, evaluate_events


TOOL_VERSION = "edr-alert-generator/1.0"


def finding_id(match):
    """Deterministic identity for a (rule, event) match."""
    basis = "|".join([
        match["rule_id"],
        match["hostname"],
        match["channel"],
        str(match["record_id"]),
    ])
    digest = hashlib.sha256(basis.encode("utf-8")).hexdigest()
    return "P25F-" + digest[:16]


def build_alert(match):
    """Deterministic portion of an alert (no runtime metadata)."""
    return {
        "finding_id": finding_id(match),
        "rule_id": match["rule_id"],
        "rule_name": match["rule_name"],
        "category": match["category"],
        "severity": match["severity"],
        "hostname": match["hostname"],
        "channel": match["channel"],
        "record_id": match["record_id"],
        "source": match["source"],
        "event_id": match["event_id"],
        "event_timestamp": match["timestamp"],
        "matched_fields": match["matched_fields"],
        "assessment": "observation_for_review",
    }


def generate_alerts(matches):
    """Return deterministic, stably ordered alerts for the given matches."""
    alerts = [build_alert(match) for match in matches]
    # Stable order: highest severity first, then by deterministic id.
    alerts.sort(key=lambda a: (-severity_rank(a["severity"]), a["finding_id"]))
    return alerts


def summarize(matches):
    unique_events = {
        (m["hostname"], m["channel"], m["record_id"]) for m in matches
    }
    by_category = {}
    for match in matches:
        by_category[match["category"]] = by_category.get(match["category"], 0) + 1
    return {
        "total_alerts": len(matches),
        "unique_events": len(unique_events),
        "by_severity_match": severity_distribution(matches, per="match"),
        "by_severity_event": severity_distribution(matches, per="event"),
        "by_category": by_category,
    }


def build_report(matches, dataset=None, generated_at=None):
    """Full report: deterministic summary + alerts, plus a runtime block."""
    return {
        "report_type": "edr_findings",
        "runtime": {
            "tool": TOOL_VERSION,
            "dataset": dataset,
            "generated_at": (
                generated_at
                or datetime.now(timezone.utc).isoformat()
            ),
        },
        "summary": summarize(matches),
        "alerts": generate_alerts(matches),
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Project 25 EDR Alert Generator")
    parser.add_argument("dataset")
    parser.add_argument("--rules", default="config/edr/rules.json")
    parser.add_argument("--out", help="optional path to write the JSON report")
    args = parser.parse_args()

    result = load_events(args.dataset)
    stats = result["statistics"]
    if (
        not result["events"]
        or stats["invalid_events"]
        or stats["duplicate_events"]
    ):
        raise SystemExit("Input dataset validation failed")

    rules = load_rules(args.rules)
    matches = evaluate_events(result["events"], rules)
    report = build_report(matches, dataset=args.dataset)

    text = json.dumps(report, indent=2)
    if args.out:
        from pathlib import Path
        Path(args.out).write_text(text, encoding="utf-8")

    print("=" * 50)
    print("PROJECT 25 - EDR ALERT GENERATOR")
    print("=" * 50)
    print(json.dumps(report["summary"], indent=2))
    print("\nTotal alerts:", len(report["alerts"]))
    print("First alert (by severity):")
    if report["alerts"]:
        print(json.dumps(report["alerts"][0], indent=2))
    print("\nFINAL STATUS: COMPLETED")
