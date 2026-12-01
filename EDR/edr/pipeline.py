"""Phase 06.12 - End-to-end EDR pipeline orchestrator.

Chains the authorized defensive components into a single run:

  load_events -> validate -> rule engine -> severity -> alerts
             -> behavioral correlation -> telemetry quality
             -> (optional) SQLite persistence -> (optional) evaluation

Returns one consolidated, JSON-serialisable report. Rule matches are benign
observations for review, not confirmed attacks.
"""

import json
from pathlib import Path

from edr.core.event_loader import load_events
from edr.core.severity import severity_distribution
from edr.core.alert_generator import summarize as alert_summary, generate_alerts
from edr.rules.rule_engine import load_rules, evaluate_events
from edr.correlation.correlation_engine import correlate_processes
from edr.correlation.correlation_engine import summarize as correlation_summary
from edr.evaluation.quality_analysis import analyze_quality
from edr.evaluation.experiment_eval import evaluate as experiment_evaluate


def run_pipeline(dataset, rules_path="config/edr/rules.json",
                 ground_truth=None, db_path=None):
    load_result = load_events(dataset)
    stats = load_result["statistics"]
    if not load_result["events"] or stats["invalid_events"] or stats["duplicate_events"]:
        raise ValueError("Input dataset failed validation")

    events = load_result["events"]
    rules = load_rules(rules_path)
    matches = evaluate_events(events, rules)

    correlations, uncorrelated = correlate_processes(events)
    alerts_meta = alert_summary(matches)

    report = {
        "report_type": "edr_pipeline",
        "stages": {
            "load": stats,
            "detection": {
                "rules_loaded": len(rules),
                "rules_enabled": sum(r["enabled"] for r in rules),
                "total_matches": len(matches),
                "unique_matched_events": alerts_meta["unique_events"],
            },
            "severity": {
                "by_match": severity_distribution(matches, per="match"),
                "by_event": severity_distribution(matches, per="event"),
            },
            "alerts": alerts_meta,
            "correlation": correlation_summary(correlations, uncorrelated),
            "quality": analyze_quality(events),
        },
    }

    if ground_truth is not None:
        gt = json.loads(Path(ground_truth).read_text(encoding="utf-8-sig"))
        report["stages"]["evaluation"] = experiment_evaluate(
            events, matches, rules, gt
        )

    if db_path is not None:
        from edr.storage.event_store import connect, init_db, persist, integrity
        conn = connect(db_path)
        init_db(conn)
        persist_counts = persist(conn, matches)
        facts = integrity(conn)
        conn.close()
        report["stages"]["persistence"] = {
            "persist": persist_counts,
            "integrity": facts,
        }

    report["alerts_sample"] = generate_alerts(matches)[:1]
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Project 25 EDR Pipeline")
    parser.add_argument("dataset")
    parser.add_argument("--rules", default="config/edr/rules.json")
    parser.add_argument("--ground-truth")
    parser.add_argument("--db")
    parser.add_argument("--out")
    args = parser.parse_args()

    report = run_pipeline(
        args.dataset,
        rules_path=args.rules,
        ground_truth=args.ground_truth,
        db_path=args.db,
    )
    text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")

    print("=" * 50)
    print("PROJECT 25 - EDR END-TO-END PIPELINE")
    print("=" * 50)
    print(text)
    print("\nFINAL STATUS: COMPLETED")
