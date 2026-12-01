"""Phase 06.10 - Controlled detection testing.

Runs the full detection pipeline over a clearly-labelled SYNTHETIC fixture
(tests/fixtures/synthetic_detection_fixture.jsonl) and compares the observed
detections against hand-authored synthetic ground truth. The fixture is not
real telemetry and is kept separate from datasets/windows/.
"""

import json
import unittest
from collections import Counter
from pathlib import Path

from edr.core.event_loader import load_events
from edr.core.severity import severity_distribution
from edr.rules.rule_engine import load_rules, evaluate_events

FIXTURES = Path(__file__).resolve().parent / "fixtures"
FIXTURE = FIXTURES / "synthetic_detection_fixture.jsonl"
EXPECTED = FIXTURES / "synthetic_detection_expected.json"
RULES = Path(__file__).resolve().parents[1] / "config" / "edr" / "rules.json"


class TestControlledDetection(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        cls.result = load_events(FIXTURE)
        cls.rules = load_rules(RULES)
        cls.matches = evaluate_events(cls.result["events"], cls.rules)

    def test_01_dataset_loads_clean(self):
        stats = self.result["statistics"]
        self.assertEqual(stats["total_lines"], self.expected["total_events"])
        self.assertEqual(stats["valid_events"], self.expected["valid_events"])
        self.assertEqual(stats["invalid_events"], self.expected["invalid_events"])
        self.assertEqual(stats["duplicate_events"], self.expected["duplicate_events"])

    def test_02_total_and_unique_matches(self):
        unique = {
            (m["hostname"], m["channel"], m["record_id"]) for m in self.matches
        }
        self.assertEqual(len(self.matches), self.expected["total_matches"])
        self.assertEqual(len(unique), self.expected["unique_matched_events"])

    def test_03_per_rule_counts(self):
        counts = Counter(m["rule_id"] for m in self.matches)
        self.assertEqual(
            {k: counts[k] for k in self.expected["per_rule"]},
            self.expected["per_rule"],
        )

    def test_04_per_category_counts(self):
        counts = Counter(m["category"] for m in self.matches)
        self.assertEqual(dict(counts), self.expected["per_category"])

    def test_05_negative_case_logon_not_matched(self):
        matched_records = {m["record_id"] for m in self.matches}
        self.assertNotIn(7, matched_records)  # record 7 = benign logon

    def test_06_event_severity_distribution(self):
        dist = severity_distribution(self.matches, per="event")
        expected = {
            k: v for k, v in self.expected["event_severity"].items()
            if k in ("informational", "low", "medium", "high", "critical")
        }
        self.assertEqual(dist, expected)

    def test_07_unattributed_event_is_data_quality_low(self):
        # record 3 (null image) must be flagged by R003 (data_quality, low)
        r3 = [m for m in self.matches if m["record_id"] == 3]
        self.assertIn("P25-R003", {m["rule_id"] for m in r3})


if __name__ == "__main__":
    unittest.main()
