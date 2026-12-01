import json
from pathlib import Path
from collections import Counter

from edr.core.event_loader import load_events, REQUIRED_FIELDS


VALID_SEVERITIES = {
    "informational", "low", "medium",
    "high", "critical"
}

VALID_CATEGORIES = {
    "monitoring", "data_quality", "security_review"
}


def load_rules(file_path):
    document = json.loads(
        Path(file_path).read_text(encoding="utf-8")
    )

    if not isinstance(document, dict):
        raise ValueError("Invalid rule document")

    if document.get("version") != "1.0":
        raise ValueError("Unsupported rule version")

    rules = document.get("rules")

    if not isinstance(rules, list) or not rules:
        raise ValueError("Rules must be a non-empty list")

    seen_ids = set()

    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError("Invalid rule object")

        for field in ("id", "name", "description"):
            value = rule.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid rule field: {field}")

        if rule["id"] in seen_ids:
            raise ValueError("Duplicate rule ID")

        seen_ids.add(rule["id"])

        if type(rule.get("enabled")) is not bool:
            raise ValueError("Invalid enabled field")

        if rule.get("severity") not in VALID_SEVERITIES:
            raise ValueError("Invalid rule severity")

        if rule.get("category") not in VALID_CATEGORIES:
            raise ValueError("Invalid rule category")

        conditions = rule.get("conditions")

        if not isinstance(conditions, list) or not conditions:
            raise ValueError("Rule requires conditions")

        for condition in conditions:
            if not isinstance(condition, dict):
                raise ValueError("Invalid condition")

            if condition.get("field") not in REQUIRED_FIELDS:
                raise ValueError("Unknown event field")

            operator = condition.get("operator")

            if operator not in ("equals", "is_null"):
                raise ValueError("Unsupported operator")

            if operator == "equals" and "value" not in condition:
                raise ValueError("Missing comparison value")

    return rules


def evaluate_condition(event, condition):
    field = condition["field"]
    operator = condition["operator"]

    if field not in event:
        return False

    actual = event[field]

    if operator == "equals":
        expected = condition["value"]
        return type(actual) is type(expected) and actual == expected

    if operator == "is_null":
        return actual is None

    raise ValueError(f"Unsupported operator: {operator}")


def evaluate_rule(event, rule):
    if not rule["enabled"]:
        return False

    return all(
        evaluate_condition(event, condition)
        for condition in rule["conditions"]
    )


def evaluate_events(events, rules):
    matches = []

    for event in events:
        for rule in rules:
            if evaluate_rule(event, rule):
                matches.append({
                    "rule_id": rule["id"],
                    "rule_name": rule["name"],
                    "category": rule["category"],
                    "severity": rule["severity"],
                    "description": rule["description"],
                    "timestamp": event["timestamp"],
                    "hostname": event["hostname"],
                    "source": event["source"],
                    "channel": event["channel"],
                    "record_id": event["record_id"],
                    "event_id": event["event_id"],
                    "matched_fields": {
                        condition["field"]:
                        event[condition["field"]]
                        for condition in rule["conditions"]
                    }
                })

    return matches


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Project 25 EDR Rule Engine"
    )

    parser.add_argument("dataset")
    parser.add_argument(
        "--rules",
        default="config/edr/rules.json"
    )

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

    matched_events = {
        (m["hostname"], m["channel"], m["record_id"])
        for m in matches
    }

    print("=" * 50)
    print("PROJECT 25 - EDR RULE ENGINE")
    print("=" * 50)

    print("Events evaluated:", len(result["events"]))
    print("Rules loaded:", len(rules))
    print("Enabled rules:", sum(r["enabled"] for r in rules))
    print("Total rule matches:", len(matches))
    print("Unique matched events:", len(matched_events))

    counts = Counter(m["rule_id"] for m in matches)

    print("\nRULE DISTRIBUTION")

    for rule in rules:
        print(rule["id"], "|", rule["name"], ":", counts[rule["id"]])

    print("\nCATEGORY DISTRIBUTION")

    for category, count in Counter(
        m["category"] for m in matches
    ).items():
        print(category, ":", count)

    print("\nFINAL STATUS: COMPLETED")
