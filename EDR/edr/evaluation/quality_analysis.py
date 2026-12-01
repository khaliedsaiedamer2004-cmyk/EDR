"""Phase 06.8 - Telemetry quality analysis.

Quantifies data-quality properties of a normalised dataset, independent of
detection. Primary metric: network-event process attribution completeness,
which reproduces research finding RF-02. Quality gaps describe telemetry
limitations, not adversary evasion.
"""

from collections import Counter


# A network event is considered fully attributed when all three process
# identity fields are present.
ATTRIBUTION_FIELDS = ("image", "process_guid", "user")

NETWORK_SOURCE = "Sysmon"
NETWORK_EVENT_ID = 3


def is_network_event(event):
    return (
        event.get("source") == NETWORK_SOURCE
        and event.get("event_id") == NETWORK_EVENT_ID
    )


def is_fully_attributed(event):
    return all(event.get(field) is not None for field in ATTRIBUTION_FIELDS)


def analyze_quality(events):
    by_source = Counter(e.get("source") for e in events)

    network = [e for e in events if is_network_event(e)]
    attributed = [e for e in network if is_fully_attributed(e)]
    missing = [e for e in network if not is_fully_attributed(e)]

    attribution_rate = (
        round(len(attributed) / len(network), 4) if network else None
    )

    # Null-field counts across Sysmon events, per attribution field.
    sysmon = [e for e in events if e.get("source") == "Sysmon"]
    null_counts = {
        field: sum(1 for e in sysmon if e.get(field) is None)
        for field in ATTRIBUTION_FIELDS
    }

    return {
        "total_events": len(events),
        "by_source": dict(by_source),
        "network_attribution": {
            "network_events": len(network),
            "fully_attributed": len(attributed),
            "missing_attribution": len(missing),
            "attribution_rate": attribution_rate,
            "missing_record_ids": sorted(
                e["record_id"] for e in missing
            ),
        },
        "sysmon_null_field_counts": null_counts,
        "sysmon_events": len(sysmon),
    }


if __name__ == "__main__":
    import argparse
    import json
    from edr.core.event_loader import load_events

    parser = argparse.ArgumentParser(
        description="Project 25 EDR Telemetry Quality Analysis"
    )
    parser.add_argument("dataset")
    args = parser.parse_args()

    result = load_events(args.dataset)
    if not result["events"]:
        raise SystemExit("No valid events")

    report = analyze_quality(result["events"])

    print("=" * 50)
    print("PROJECT 25 - EDR TELEMETRY QUALITY ANALYSIS")
    print("=" * 50)
    print(json.dumps(report, indent=2))
    print("\nFINAL STATUS: COMPLETED")
