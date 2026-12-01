import unittest

from edr.evaluation.quality_analysis import (
    is_network_event,
    is_fully_attributed,
    analyze_quality,
)


def net(record_id, image, guid, user):
    return {
        "source": "Sysmon", "event_id": 3, "record_id": record_id,
        "image": image, "process_guid": guid, "user": user,
    }


def proc(record_id, guid="{g}", image="x.exe", user="U"):
    return {
        "source": "Sysmon", "event_id": 1, "record_id": record_id,
        "image": image, "process_guid": guid, "user": user,
    }


class TestPredicates(unittest.TestCase):

    def test_01_network_event_detected(self):
        self.assertTrue(is_network_event(net(1, "x", "g", "u")))

    def test_02_non_network(self):
        self.assertFalse(is_network_event(proc(1)))

    def test_03_fully_attributed_true(self):
        self.assertTrue(is_fully_attributed(net(1, "x", "g", "u")))

    def test_04_fully_attributed_false_missing_image(self):
        self.assertFalse(is_fully_attributed(net(1, None, "g", "u")))


class TestAnalyze(unittest.TestCase):

    def test_01_attribution_rate(self):
        events = [
            net(1, "a.exe", "g1", "U"),
            net(2, "b.exe", "g2", "U"),
            net(3, None, None, None),  # missing
        ]
        r = analyze_quality(events)["network_attribution"]
        self.assertEqual(r["network_events"], 3)
        self.assertEqual(r["fully_attributed"], 2)
        self.assertEqual(r["missing_attribution"], 1)
        self.assertEqual(r["attribution_rate"], round(2 / 3, 4))
        self.assertEqual(r["missing_record_ids"], [3])

    def test_02_no_network_events(self):
        r = analyze_quality([proc(1)])["network_attribution"]
        self.assertIsNone(r["attribution_rate"])
        self.assertEqual(r["network_events"], 0)

    def test_03_by_source_counts(self):
        events = [proc(1), net(2, "x", "g", "u"),
                  {"source": "Windows Security", "event_id": 4688, "record_id": 3}]
        r = analyze_quality(events)
        self.assertEqual(r["by_source"]["Sysmon"], 2)
        self.assertEqual(r["by_source"]["Windows Security"], 1)

    def test_04_null_field_counts(self):
        events = [net(1, None, None, None), proc(2)]
        r = analyze_quality(events)["sysmon_null_field_counts"]
        self.assertEqual(r["image"], 1)
        self.assertEqual(r["process_guid"], 1)
        self.assertEqual(r["user"], 1)


if __name__ == "__main__":
    unittest.main()
