
import json
from pathlib import Path
from collections import Counter
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]

DATASET = ROOT / "datasets/windows/telemetry-experiment-v1.jsonl"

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

records = []
errors = []
seen = set()
duplicates = 0

print("=" * 50)
print("PROJECT 25 - WINDOWS DATASET VALIDATOR")
print("=" * 50)

with DATASET.open("r", encoding="utf-8-sig") as file:
    for line_number, line in enumerate(file, 1):

        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            errors.append(f"Invalid JSON at line {line_number}")
            continue

        if not isinstance(record, dict):
            errors.append(f"Invalid object at line {line_number}")
            continue

        records.append(record)

        missing = REQUIRED_FIELDS - record.keys()

        if missing:
            errors.append(
                f"Line {line_number}: Missing fields {missing}"
            )
            continue

        key = (
            record["hostname"],
            record["channel"],
            record["record_id"],
        )

        if key in seen:
            duplicates += 1

        seen.add(key)

        for field in ["event_id", "record_id"]:
            if type(record[field]) is not int:
                errors.append(
                    f"Line {line_number}: Invalid {field}"
                )

        for field in ["process_id", "destination_port"]:
            value = record[field]

            if value is not None and type(value) is not int:
                errors.append(
                    f"Line {line_number}: Invalid {field}"
                )

        for field in ["timestamp", "collected_at"]:
            try:
                value = record[field].replace("Z", "+00:00")
                parsed = datetime.fromisoformat(value)

                if parsed.tzinfo is None:
                    raise ValueError("Missing timezone")

            except (ValueError, TypeError, AttributeError):
                errors.append(
                    f"Line {line_number}: Invalid {field}"
                )

        if not isinstance(record["event_data"], dict):
            errors.append(
                f"Line {line_number}: Invalid event_data"
            )

        if record["schema_version"] != "1.0":
            errors.append(
                f"Line {line_number}: Unsupported schema version"
            )

sources = Counter(r.get("source") for r in records)

event_types = Counter(
    (r.get("source"), r.get("event_id"))
    for r in records
)

print(f"Dataset: {DATASET.name}")
print(f"Total records: {len(records)}")
print(f"Required fields: {len(REQUIRED_FIELDS)}")
print(f"Validation errors: {len(errors)}")
print(f"Duplicate records: {duplicates}")

print("\nSOURCE DISTRIBUTION")

for source, count in sources.items():
    print(f"{source}: {count}")

print("\nEVENT DISTRIBUTION")

for (source, event_id), count in event_types.most_common():
    print(f"{source} | Event {event_id}: {count}")

passed = (
    not errors
    and duplicates == 0
    and len(records) == 342
    and sources == {
        "Sysmon": 186,
        "Windows Security": 156
    }
)

print("\n" + "=" * 50)

if passed:
    print("FINAL STATUS: PASS")
else:
    print("FINAL STATUS: FAIL")

    for error in errors:
        print(error)

print("=" * 50)

raise SystemExit(0 if passed else 1)
