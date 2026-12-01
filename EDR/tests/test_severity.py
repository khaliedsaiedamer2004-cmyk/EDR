import unittest

from edr.core.severity import (
    severity_rank,
    max_severity,
    classify_events,
    severity_distribution,
    SEVERITY_ORDER,
)


def match(severity, record_id, hostname="H", channel="C"):
    return {
        "severity": severity,
        "hostname": hostname,
        "channel": channel,
        "record_id": record_id,
    }


class TestSeverityRank(unittest.TestCase):

    def test_01_order_is_ascending(self):
        ranks = [severity_rank(s) for s in SEVERITY_ORDER]
        self.assertEqual(ranks, sorted(ranks))

    def test_02_critical_outranks_informational(self):
        self.assertGreater(severity_rank("critical"), severity_rank("informational"))

    def test_03_unknown_severity_raises(self):
        with self.assertRaises(ValueError):
            severity_rank("urgent")


class TestMaxSeverity(unittest.TestCase):

    def test_01_picks_highest(self):
        self.assertEqual(max_severity(["informational", "medium", "low"]), "medium")

    def test_02_single_value(self):
        self.assertEqual(max_severity(["high"]), "high")

    def test_03_empty_is_none(self):
        self.assertIsNone(max_severity([]))


class TestClassifyEvents(unittest.TestCase):

    def test_01_event_takes_max_of_its_rules(self):
        # same event (record 1) matched by informational + low -> low
        matches = [match("informational", 1), match("low", 1)]
        result = classify_events(matches)
        self.assertEqual(result[("H", "C", 1)], "low")

    def test_02_distinct_events_independent(self):
        matches = [match("informational", 1), match("medium", 2)]
        result = classify_events(matches)
        self.assertEqual(result[("H", "C", 1)], "informational")
        self.assertEqual(result[("H", "C", 2)], "medium")

    def test_03_unique_event_count(self):
        matches = [match("informational", 1), match("low", 1), match("medium", 2)]
        self.assertEqual(len(classify_events(matches)), 2)


class TestSeverityDistribution(unittest.TestCase):

    def test_01_per_match_counts_every_match(self):
        matches = [match("informational", 1), match("low", 1), match("medium", 2)]
        self.assertEqual(
            severity_distribution(matches, per="match"),
            {"informational": 1, "low": 1, "medium": 1},
        )

    def test_02_per_event_uses_max(self):
        matches = [match("informational", 1), match("low", 1), match("medium", 2)]
        # event 1 -> low, event 2 -> medium
        self.assertEqual(
            severity_distribution(matches, per="event"),
            {"low": 1, "medium": 1},
        )

    def test_03_invalid_mode_raises(self):
        with self.assertRaises(ValueError):
            severity_distribution([], per="bogus")

    def test_04_output_in_canonical_order(self):
        matches = [match("medium", 1), match("informational", 2)]
        keys = list(severity_distribution(matches, per="match").keys())
        self.assertEqual(keys, ["informational", "medium"])


if __name__ == "__main__":
    unittest.main()
