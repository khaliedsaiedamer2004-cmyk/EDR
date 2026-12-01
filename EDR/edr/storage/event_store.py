"""Phase 06.9 - SQLite persistence for matched events and findings.

Persists rule-engine output into the existing schema:
- one ``security_events`` row per unique matched event (effective max severity);
- one ``alerts`` row per rule match, linked by foreign key to its event.

Guarantees:
- Foreign keys enforced (PRAGMA foreign_keys = ON) so an alert cannot reference
  a missing event.
- Idempotent: re-running the same input inserts nothing new (dedup on a
  deterministic event signature, and on (event_id, rule_name) for alerts).
- Transactional: all-or-nothing per persist() call.
- Non-destructive: operates on whatever database path it is given; development
  and tests use a temporary database. It never targets the production DB
  implicitly.

A persisted alert is an observation for review, not a confirmed attack.
"""

import json
import sqlite3
from pathlib import Path

from edr.core.severity import classify_events

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = ROOT / "database" / "schema.sql"


def connect(db_path):
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    """Create tables if absent (schema uses CREATE TABLE IF NOT EXISTS)."""
    conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    conn.commit()


def event_signature(match):
    """Deterministic JSON signature of a matched event's identity."""
    return json.dumps(
        {
            "hostname": match["hostname"],
            "channel": match["channel"],
            "record_id": match["record_id"],
            "source": match["source"],
            "event_id": match["event_id"],
            "timestamp": match["timestamp"],
        },
        sort_keys=True,
    )


def _event_identity(match):
    return (match["hostname"], match["channel"], match["record_id"])


def persist(conn, matches):
    """Persist matches into security_events + alerts. Idempotent, transactional."""
    event_severity = classify_events(matches)

    # Deterministic order: by event identity then rule id.
    ordered = sorted(
        matches,
        key=lambda m: (m["hostname"], m["channel"], m["record_id"], m["rule_id"]),
    )

    counts = {
        "events_inserted": 0,
        "events_skipped": 0,
        "alerts_inserted": 0,
        "alerts_skipped": 0,
    }

    try:
        conn.execute("BEGIN")
        event_row_id = {}  # identity -> security_events.id

        for match in ordered:
            identity = _event_identity(match)

            if identity not in event_row_id:
                signature = event_signature(match)
                existing = conn.execute(
                    "SELECT id FROM security_events WHERE raw_data = ?",
                    (signature,),
                ).fetchone()

                if existing:
                    event_row_id[identity] = existing[0]
                    counts["events_skipped"] += 1
                else:
                    cursor = conn.execute(
                        """INSERT INTO security_events
                           (timestamp, source, event_type, severity, description, raw_data)
                           VALUES (?, ?, ?, ?, ?, ?)""",
                        (
                            match["timestamp"],
                            match["source"],
                            f"{match['source']}:{match['event_id']}",
                            event_severity[identity],
                            "Matched telemetry event (observation for review)",
                            signature,
                        ),
                    )
                    event_row_id[identity] = cursor.lastrowid
                    counts["events_inserted"] += 1

            eid = event_row_id[identity]
            already = conn.execute(
                "SELECT id FROM alerts WHERE event_id = ? AND rule_name = ?",
                (eid, match["rule_name"]),
            ).fetchone()

            if already:
                counts["alerts_skipped"] += 1
                continue

            conn.execute(
                """INSERT INTO alerts
                   (timestamp, event_id, rule_name, severity, description)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    match["timestamp"],
                    eid,
                    match["rule_name"],
                    match["severity"],
                    f"{match['rule_id']}: {match['description']}",
                ),
            )
            counts["alerts_inserted"] += 1

        conn.commit()
    except Exception:
        conn.rollback()
        raise

    return counts


def integrity(conn):
    """Return integrity facts: PRAGMA check, row counts, orphan-alert count."""
    check = conn.execute("PRAGMA integrity_check").fetchone()[0]
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    events = conn.execute("SELECT COUNT(*) FROM security_events").fetchone()[0]
    alerts = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
    orphans = conn.execute(
        """SELECT COUNT(*) FROM alerts a
           LEFT JOIN security_events e ON a.event_id = e.id
           WHERE e.id IS NULL"""
    ).fetchone()[0]
    return {
        "integrity_check": check,
        "foreign_key_violations": len(fk),
        "security_events": events,
        "alerts": alerts,
        "orphan_alerts": orphans,
    }


if __name__ == "__main__":
    import argparse
    from edr.core.event_loader import load_events
    from edr.rules.rule_engine import load_rules, evaluate_events

    parser = argparse.ArgumentParser(description="Project 25 EDR Event Store")
    parser.add_argument("dataset")
    parser.add_argument("--rules", default="config/edr/rules.json")
    parser.add_argument(
        "--db", required=True,
        help="target SQLite path (use a temporary/dev DB, not the production DB)",
    )
    args = parser.parse_args()

    result = load_events(args.dataset)
    stats = result["statistics"]
    if not result["events"] or stats["invalid_events"] or stats["duplicate_events"]:
        raise SystemExit("Input dataset validation failed")

    rules = load_rules(args.rules)
    matches = evaluate_events(result["events"], rules)

    conn = connect(args.db)
    init_db(conn)
    counts = persist(conn, matches)
    facts = integrity(conn)
    conn.close()

    print("=" * 50)
    print("PROJECT 25 - EDR EVENT STORE")
    print("=" * 50)
    print(json.dumps({"persist": counts, "integrity": facts}, indent=2))
    print("\nFINAL STATUS: COMPLETED")
