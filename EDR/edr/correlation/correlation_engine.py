"""Phase 06.7 - Defensive behavioral correlation.

Groups Sysmon telemetry into per-process behavioral profiles keyed by
``process_guid``. The GUID is used as the correlation key because it is unique
per process instance and therefore safe against PID reuse (two different
processes can share a numeric PID over time, but not a GUID).

Safety rules (from the project protocol and research findings):
- Events with a null or all-zero GUID are NOT correlated; they are reported as
  uncorrelated (this is the RF-02 attribution gap, not evidence of evasion).
- Correlation describes benign observed behaviour. A correlated process
  lifecycle is not a confirmed attack.
"""

from collections import defaultdict
from datetime import datetime


def _parse(ts):
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (ValueError, TypeError, AttributeError):
        return None


def valid_guid(guid):
    """A usable correlation key: a non-empty string that is not all zeros."""
    if not isinstance(guid, str) or not guid.strip():
        return False
    stripped = guid.strip("{}").replace("-", "")
    return set(stripped) != {"0"}


def correlate_processes(events):
    """Return (correlations, uncorrelated_events).

    ``correlations`` is one profile per valid process GUID among Sysmon events;
    ``uncorrelated_events`` are Sysmon events whose GUID cannot serve as a key.
    """
    groups = defaultdict(list)
    uncorrelated = []

    for event in events:
        if event.get("source") != "Sysmon":
            continue
        guid = event.get("process_guid")
        if valid_guid(guid):
            groups[guid].append(event)
        else:
            uncorrelated.append(event)

    correlations = []
    for guid, group in groups.items():
        event_ids = sorted(e["event_id"] for e in group)
        has_create = 1 in event_ids
        has_terminate = 5 in event_ids
        representative = next(
            (e for e in group if e["event_id"] == 1), group[0]
        )
        timestamps = sorted(e["timestamp"] for e in group)

        profile = {
            "process_guid": guid,
            "image": representative.get("image"),
            "process_id": representative.get("process_id"),
            "user": representative.get("user"),
            "event_ids": event_ids,
            "event_count": len(group),
            "has_create": has_create,
            "has_terminate": has_terminate,
            "lifecycle_complete": has_create and has_terminate,
            "first_timestamp": timestamps[0],
            "last_timestamp": timestamps[-1],
        }

        if has_create and has_terminate:
            created = _parse(
                next(e["timestamp"] for e in group if e["event_id"] == 1)
            )
            # last terminate for this GUID
            terminated = _parse(
                max(e["timestamp"] for e in group if e["event_id"] == 5)
            )
            if created and terminated:
                profile["lifetime_seconds"] = round(
                    (terminated - created).total_seconds(), 3
                )

        correlations.append(profile)

    correlations.sort(key=lambda c: (c["first_timestamp"], c["process_guid"]))
    return correlations, uncorrelated


def summarize(correlations, uncorrelated):
    complete = sum(c["lifecycle_complete"] for c in correlations)
    create_only = sum(
        c["has_create"] and not c["has_terminate"] for c in correlations
    )
    terminate_only = sum(
        c["has_terminate"] and not c["has_create"] for c in correlations
    )
    return {
        "correlated_processes": len(correlations),
        "complete_lifecycles": complete,
        "create_only": create_only,
        "terminate_only": terminate_only,
        "other_profiles": len(correlations) - complete - create_only - terminate_only,
        "uncorrelated_sysmon_events": len(uncorrelated),
    }


if __name__ == "__main__":
    import argparse
    import json
    from edr.core.event_loader import load_events

    parser = argparse.ArgumentParser(
        description="Project 25 EDR Behavioral Correlation"
    )
    parser.add_argument("dataset")
    args = parser.parse_args()

    result = load_events(args.dataset)
    if not result["events"]:
        raise SystemExit("No valid events")

    correlations, uncorrelated = correlate_processes(result["events"])
    summary = summarize(correlations, uncorrelated)

    print("=" * 50)
    print("PROJECT 25 - EDR BEHAVIORAL CORRELATION")
    print("=" * 50)
    print(json.dumps(summary, indent=2))
    print("\nExample correlated process:")
    complete = [c for c in correlations if c["lifecycle_complete"]]
    if complete:
        print(json.dumps(complete[0], indent=2))
    print("\nFINAL STATUS: COMPLETED")
