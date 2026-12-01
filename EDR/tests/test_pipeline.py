import unittest
import tempfile
from pathlib import Path

from edr.pipeline import run_pipeline

FIXTURES = Path(__file__).resolve().parent / "fixtures"
FIXTURE = FIXTURES / "synthetic_detection_fixture.jsonl"
RULES = Path(__file__).resolve().parents[1] / "config" / "edr" / "rules.json"


class TestPipeline(unittest.TestCase):
    """Phase 06.12 integration test over the synthetic fixture."""

    def test_01_runs_all_core_stages(self):
        report = run_pipeline(FIXTURE, rules_path=RULES)
        stages = report["stages"]
        for name in ("load", "detection", "severity", "alerts", "correlation", "quality"):
            self.assertIn(name, stages)

    def test_02_detection_counts_match_fixture(self):
        report = run_pipeline(FIXTURE, rules_path=RULES)
        det = report["stages"]["detection"]
        self.assertEqual(det["total_matches"], 7)
        self.assertEqual(det["unique_matched_events"], 6)

    def test_03_persistence_stage_with_temp_db(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "pipe.db"
            report = run_pipeline(FIXTURE, rules_path=RULES, db_path=db)
            pers = report["stages"]["persistence"]
            self.assertEqual(pers["persist"]["events_inserted"], 6)
            self.assertEqual(pers["persist"]["alerts_inserted"], 7)
            self.assertEqual(pers["integrity"]["integrity_check"], "ok")
            self.assertEqual(pers["integrity"]["orphan_alerts"], 0)

    def test_04_rejects_invalid_dataset(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.jsonl"
            bad.write_text("{not json}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                run_pipeline(bad, rules_path=RULES)

    def test_05_json_serialisable(self):
        import json
        report = run_pipeline(FIXTURE, rules_path=RULES)
        json.dumps(report)  # must not raise


if __name__ == "__main__":
    unittest.main()
