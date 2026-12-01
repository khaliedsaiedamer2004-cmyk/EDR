import json
import unittest
import tempfile
from pathlib import Path

from edr.storage.event_store import connect, init_db, persist, integrity


def match(rule_id, rule_name, severity, category, record_id,
          hostname="H", channel="C", source="Sysmon", event_id=1):
    return {
        "rule_id": rule_id,
        "rule_name": rule_name,
        "category": category,
        "severity": severity,
        "description": "desc",
        "timestamp": "2026-11-30T10:00:00Z",
        "hostname": hostname,
        "source": source,
        "channel": channel,
        "record_id": record_id,
        "event_id": event_id,
        "matched_fields": {},
    }


class TestEventStore(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.db = Path(self.dir.name) / "test.db"
        self.conn = connect(self.db)
        init_db(self.conn)

    def tearDown(self):
        self.conn.close()
        self.dir.cleanup()

    def test_01_schema_created(self):
        tables = {
            r[0] for r in self.conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        self.assertTrue({"security_events", "alerts", "network_events"} <= tables)

    def test_02_basic_persist_counts(self):
        matches = [
            match("R1", "Rule One", "informational", "monitoring", 1),
            match("R2", "Rule Two", "medium", "security_review", 2),
        ]
        counts = persist(self.conn, matches)
        self.assertEqual(counts["events_inserted"], 2)
        self.assertEqual(counts["alerts_inserted"], 2)

    def test_03_two_rules_one_event_shares_event_row(self):
        matches = [
            match("R1", "Rule One", "informational", "monitoring", 1),
            match("R2", "Rule Two", "low", "data_quality", 1),  # same event
        ]
        counts = persist(self.conn, matches)
        self.assertEqual(counts["events_inserted"], 1)   # one event row
        self.assertEqual(counts["alerts_inserted"], 2)   # two alerts

    def test_04_event_severity_is_max(self):
        matches = [
            match("R1", "Rule One", "informational", "monitoring", 1),
            match("R2", "Rule Two", "medium", "security_review", 1),
        ]
        persist(self.conn, matches)
        sev = self.conn.execute(
            "SELECT severity FROM security_events"
        ).fetchone()[0]
        self.assertEqual(sev, "medium")

    def test_05_idempotent_second_run(self):
        matches = [match("R1", "Rule One", "medium", "security_review", 1)]
        persist(self.conn, matches)
        counts = persist(self.conn, matches)  # again
        self.assertEqual(counts["events_inserted"], 0)
        self.assertEqual(counts["alerts_inserted"], 0)
        self.assertEqual(counts["alerts_skipped"], 1)
        # exactly one row each
        self.assertEqual(
            self.conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0], 1
        )

    def test_06_foreign_key_enforced(self):
        self.assertEqual(
            self.conn.execute("PRAGMA foreign_keys").fetchone()[0], 1
        )
        with self.assertRaises(Exception):
            self.conn.execute(
                "INSERT INTO alerts (timestamp, event_id, rule_name) "
                "VALUES ('t', 999999, 'x')"
            )
            self.conn.commit()

    def test_07_integrity_no_orphans(self):
        persist(self.conn, [
            match("R1", "Rule One", "medium", "security_review", 1),
            match("R2", "Rule Two", "low", "data_quality", 2),
        ])
        facts = integrity(self.conn)
        self.assertEqual(facts["integrity_check"], "ok")
        self.assertEqual(facts["foreign_key_violations"], 0)
        self.assertEqual(facts["orphan_alerts"], 0)

    def test_08_rollback_leaves_db_unchanged(self):
        persist(self.conn, [match("R1", "Rule One", "medium", "security_review", 1)])
        before = self.conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
        bad = match("R2", "Rule Two", "medium", "security_review", 2)
        del bad["timestamp"]  # will raise inside persist -> rollback
        with self.assertRaises(Exception):
            persist(self.conn, [bad])
        after = self.conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
        self.assertEqual(before, after)

    def test_09_raw_data_is_valid_json(self):
        persist(self.conn, [match("R1", "Rule One", "medium", "security_review", 1)])
        raw = self.conn.execute(
            "SELECT raw_data FROM security_events"
        ).fetchone()[0]
        parsed = json.loads(raw)
        self.assertEqual(parsed["record_id"], 1)


if __name__ == "__main__":
    unittest.main()
