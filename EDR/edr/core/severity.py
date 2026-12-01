"""Phase 06.5 - Severity classification.

Rules carry a static severity. When a single telemetry event matches several
rules, the event's effective severity is the highest severity among the rules
it matched. This module is pure analysis: it never mutates events or matches and
cannot change the number of rule matches produced by the rule engine.
"""

from collections import Counter, defaultdict


# Canonical ordering, lowest to highest. Shared with the rule schema.
SEVERITY_ORDER = ["informational", "low", "medium", "high", "critical"]

_RANK = {name: index for index, name in enumerate(SEVERITY_ORDER)}


def severity_rank(severity):
    """Return the ordinal rank of a severity, raising on an unknown value."""
    if severity not in _RANK:
        raise ValueError(f"Unknown severity: {severity!r}")
    return _RANK[severity]


def max_severity(severities):
    """Return the highest severity in an iterable, or None if it is empty."""
    collected = list(severities)
    if not collected:
        return None
    return max(collected, key=severity_rank)


def event_identity(match):
    return (match["hostname"], match["channel"], match["record_id"])


def classify_events(matches):
    """Map each unique matched event identity to its effective (max) severity."""
    by_event = defaultdict(list)
    for match in matches:
        by_event[event_identity(match)].append(match["severity"])
    return {identity: max_severity(sevs) for identity, sevs in by_event.items()}


def severity_distribution(matches, per="match"):
    """Count severities across all matches ('match') or unique events ('event')."""
    if per == "match":
        counts = Counter(match["severity"] for match in matches)
    elif per == "event":
        counts = Counter(classify_events(matches).values())
    else:
        raise ValueError("per must be 'match' or 'event'")
    # Return in canonical order for stable, readable output.
    return {name: counts[name] for name in SEVERITY_ORDER if counts[name]}
