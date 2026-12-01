import unittest

from edr.evaluation.experiment_eval import (
    rule_trigger_tokens,
    parse_expected,
    dataset_coverage,
    ground_truth_coverage,
)


RULES = [
    {"id": "R1", "conditions": [
        {"field": "source", "operator": "equals", "value": "Sysmon"},
        {"field": "event_id", "operator": "equals", "value": 1},
    ]},
    {"id": "R2", "conditions": [
        {"field": "source", "operator": "equals", "value": "Sysmon"},
        {"field": "event_id", "operator": "equals", "value": 3},
        {"field": "image", "operator": "is_null"},
    ]},
]


def m(rule_id, category, record_id):
    return {
        "rule_id": rule_id, "category": category,
        "hostname": "H", "channel": "C", "record_id": record_id,
    }


class TestTokens(unittest.TestCase):

    def test_01_trigger_tokens(self):
        self.assertEqual(
            rule_trigger_tokens(RULES),
            {("Sysmon", 1), ("Sysmon", 3)},
        )

    def test_02_parse_expected_aliases_security(self):
        self.assertEqual(
            parse_expected("Sysmon:1;Security:4688"),
            {("Sysmon", 1), ("Windows Security", 4688)},
        )

    def test_03_parse_expected_handles_blank(self):
        self.assertEqual(parse_expected(""), set())


class TestDatasetCoverage(unittest.TestCase):

    def test_01_match_rate(self):
        events = [{}] * 10
        matches = [m("R1", "monitoring", 1), m("R1", "monitoring", 1), m("R2", "data_quality", 2)]
        cov = dataset_coverage(events, matches)
        self.assertEqual(cov["total_events"], 10)
        self.assertEqual(cov["unique_matched_events"], 2)
        self.assertEqual(cov["match_rate"], 0.2)
        self.assertEqual(cov["matches_total"], 3)


class TestGroundTruthCoverage(unittest.TestCase):

    def test_01_coverage_counts(self):
        gt = [
            {"TestId": "TC-01", "Activity": "Proc", "Classification": "Benign",
             "ExpectedEvents": "Sysmon:1;Security:4688"},   # covered by R1
            {"TestId": "TC-02", "Activity": "Term", "Classification": "Benign",
             "ExpectedEvents": "Sysmon:5;Security:4689"},   # not covered
            {"TestId": "TC-03", "Activity": "DNS", "Classification": "Benign",
             "ExpectedEvents": "Sysmon:22"},                # not covered
        ]
        r = ground_truth_coverage(gt, RULES)
        self.assertEqual(r["ground_truth_cases"], 3)
        self.assertEqual(r["cases_with_rule_coverage"], 1)
        self.assertEqual(r["coverage_ratio"], round(1 / 3, 4))
        covered_ids = [c["test_id"] for c in r["per_case"] if c["rule_covered"]]
        self.assertEqual(covered_ids, ["TC-01"])


if __name__ == "__main__":
    unittest.main()
