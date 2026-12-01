import unittest

from edr.core.alert_generator import (
    finding_id,
    build_alert,
    generate_alerts,
    summarize,
    build_report,
)


def match(rule_id, severity, category, record_id,
          hostname="H", channel="C", source="Sysmon", event_id=1):
    return {
        "rule_id": rule_id,
        "rule_name": rule_id + " name",
        "category": category,
        "severity": severity,
        "description": "d",
        "timestamp": "2026-11-30T10:00:00Z",
        "hostname": hostname,
        "source": source,
        "channel": channel,
        "record_id": record_id,
        "event_id": event_id,
        "matched_fields": {"source": source, "event_id": event_id},
    }


class TestFindingIdentity(unittest.TestCase):

    def test_01_deterministic(self):
        m = match("R1", "low", "monitoring", 5)
        self.assertEqual(finding_id(m), finding_id(m))

    def test_02_prefix_format(self):
        self.assertTrue(finding_id(match("R1", "low", "monitoring", 5)).startswith("P25F-"))

    def test_03_differs_by_rule(self):
        a = finding_id(match("R1", "low", "monitoring", 5))
        b = finding_id(match("R2", "low", "monitoring", 5))
        self.assertNotEqual(a, b)

    def test_04_differs_by_event(self):
        a = finding_id(match("R1", "low", "monitoring", 5))
        b = finding_id(match("R1", "low", "monitoring", 6))
        self.assertNotEqual(a, b)

    def test_05_identity_excludes_runtime(self):
        # build_alert must not contain volatile fields
        alert = build_alert(match("R1", "low", "monitoring", 5))
        self.assertNotIn("generated_at", alert)
        self.assertIn("finding_id", alert)


class TestGenerateAlerts(unittest.TestCase):

    def test_01_one_alert_per_match(self):
        matches = [match("R1", "low", "monitoring", 1), match("R2", "medium", "security_review", 2)]
        self.assertEqual(len(generate_alerts(matches)), 2)

    def test_02_sorted_by_severity_desc(self):
        matches = [match("R1", "informational", "monitoring", 1),
                   match("R2", "medium", "security_review", 2)]
        alerts = generate_alerts(matches)
        self.assertEqual(alerts[0]["severity"], "medium")

    def test_03_fully_deterministic_order(self):
        matches = [match("R2", "medium", "security_review", 2),
                   match("R1", "informational", "monitoring", 1),
                   match("R3", "medium", "security_review", 3)]
        self.assertEqual(generate_alerts(matches), generate_alerts(list(reversed(matches))))

    def test_04_json_serialisable(self):
        import json
        matches = [match("R1", "low", "monitoring", 1)]
        json.dumps(generate_alerts(matches))  # must not raise


class TestSummary(unittest.TestCase):

    def test_01_counts(self):
        matches = [
            match("R1", "informational", "monitoring", 1),
            match("R2", "informational", "monitoring", 1),  # same event, 2nd rule
            match("R3", "medium", "security_review", 2),
        ]
        s = summarize(matches)
        self.assertEqual(s["total_alerts"], 3)
        self.assertEqual(s["unique_events"], 2)
        self.assertEqual(s["by_category"], {"monitoring": 2, "security_review": 1})

    def test_02_report_runtime_separated(self):
        report = build_report([match("R1", "low", "monitoring", 1)],
                              dataset="x", generated_at="2026-01-01T00:00:00Z")
        self.assertIn("runtime", report)
        self.assertEqual(report["runtime"]["generated_at"], "2026-01-01T00:00:00Z")
        # alerts themselves carry no runtime timestamp
        self.assertNotIn("generated_at", report["alerts"][0])


if __name__ == "__main__":
    unittest.main()
