import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LOG_FILE = ROOT / "logs/proxy.log"
DB_FILE = ROOT / "database/project25.db"


def import_network_events():

    inserted = 0
    skipped = 0

    with sqlite3.connect(DB_FILE) as conn:

        conn.execute("BEGIN IMMEDIATE")

        for line in LOG_FILE.read_text().splitlines():

            if not line.strip():
                continue

            event = json.loads(line)

            existing = conn.execute(
                """
                SELECT id FROM network_events
                WHERE timestamp = ?
                AND source_ip = ?
                AND decision = ?
                AND reason = ?
                """,
                (
                    event["timestamp"],
                    event["source_ip"],
                    event["decision"],
                    event["reason"]
                )
            ).fetchone()

            if existing:
                skipped += 1
                continue

            conn.execute(
                """
                INSERT INTO network_events (
                    timestamp,
                    source_ip,
                    destination_ip,
                    destination_port,
                    protocol,
                    user_agent,
                    decision,
                    reason
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["timestamp"],
                    event["source_ip"],
                    "10.10.250.5",
                    8080,
                    "HTTP",
                    None,
                    event["decision"],
                    event["reason"]
                )
            )

            inserted += 1

    print(f"[PASS] Imported events: {inserted}")
    print(f"[INFO] Duplicate events skipped: {skipped}")
    print("[SUCCESS] Database import completed")


if __name__ == "__main__":
    import_network_events()
