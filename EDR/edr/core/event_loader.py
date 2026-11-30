import json
from pathlib import Path
from datetime import datetime
from collections import Counter

REQUIRED_FIELDS = {
    "schema_version",
    "timestamp",
    "collected_at",
    "hostname",
    "source",
    "channel",
    "event_id",
    "record_id",
    "event_type",
    "process_id",
    "process_guid",
    "image",
    "command_line",
    "parent_image",
    "user",
    "source_ip",
    "destination_ip",
    "destination_port",
    "event_data",
}


def validate_event(event):
    if not isinstance(event, dict):
        return "Event must be a JSON object"

    missing = REQUIRED_FIELDS - event.keys()

    if missing:
        return f"Missing fields: {sorted(missing)}"

    if event["schema_version"] != "1.0":
        return "Unsupported schema version"

    for field in (
        "hostname", "source", "channel", "event_type"
    ):
        value = event[field]

        if not isinstance(value, str) or not value.strip():
            return f"Invalid string field: {field}"

    for field in ("event_id", "record_id"):
        if type(event[field]) is not int:
            return f"Invalid integer: {field}"

        if event[field] <= 0:
            return f"Invalid numeric value: {field}"

    for field in ("process_id", "destination_port"):
        value = event[field]

        if value is not None:
            if type(value) is not int or value < 0:
                return f"Invalid nullable integer: {field}"

    port = event["destination_port"]

    if port is not None and not 0 <= port <= 65535:
        return "Invalid destination port"

    for field in ("timestamp", "collected_at"):
        try:
            value = event[field].replace("Z", "+00:00")
            parsed = datetime.fromisoformat(value)

            if parsed.tzinfo is None:
                return f"Missing timezone: {field}"

        except (ValueError, TypeError, AttributeError):
            return f"Invalid timestamp: {field}"

    if not isinstance(event["event_data"], dict):
        return "Invalid event_data object"

    for field in (
        "process_guid", "image", "command_line",
        "parent_image", "user", "source_ip",
        "destination_ip"
    ):
        value = event[field]

        if value is not None and not isinstance(value, str):
            return f"Invalid nullable string: {field}"

    return None


def event_identity(event):
    return (
        event["hostname"],
        event["channel"],
        event["record_id"],
    )


def load_events(file_path):
    events = []
    errors = []
    seen = set()
    duplicates = 0
    total_lines = 0

    with Path(file_path).open(
        "r", encoding="utf-8-sig"
    ) as file:

        for line_number, line in enumerate(file, 1):
            total_lines += 1

            try:
                event = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append({
                    "line": line_number,
                    "reason": f"Invalid JSON: {exc.msg}"
                })
                continue

            error = validate_event(event)

            if error:
                errors.append({
                    "line": line_number,
                    "reason": error
                })
                continue

            identity = event_identity(event)

            if identity in seen:
                duplicates += 1
                continue

            seen.add(identity)
            events.append(event)

    return {
        "events": events,
        "errors": errors,
        "statistics": {
            "total_lines": total_lines,
            "valid_events": len(events),
            "invalid_events": len(errors),
            "duplicate_events": duplicates,
            "sources": dict(Counter(
                event["source"] for event in events
            ))
        }
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Project 25 EDR Event Loader"
    )

    parser.add_argument("dataset")
    args = parser.parse_args()

    result = load_events(args.dataset)
    stats = result["statistics"]

    print("=" * 50)
    print("PROJECT 25 - EDR EVENT LOADER")
    print("=" * 50)

    print(json.dumps(stats, indent=4))

    if result["errors"]:
        print(json.dumps(result["errors"], indent=4))

    passed = (
        stats["valid_events"] > 0
        and stats["invalid_events"] == 0
        and stats["duplicate_events"] == 0
    )

    print("\nFINAL STATUS:", "PASS" if passed else "FAIL")

    raise SystemExit(0 if passed else 1)
