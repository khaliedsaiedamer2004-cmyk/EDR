import unittest

from edr.correlation.correlation_engine import (
    valid_guid,
    correlate_processes,
    summarize,
)


def ev(event_id, guid, record_id, ts, image="x.exe", pid=100, source="Sysmon"):
    return {
        "source": source,
        "event_id": event_id,
        "record_id": record_id,
        "process_id": pid,
        "process_guid": guid,
        "image": image,
        "user": "U",
        "timestamp": ts,
    }


G1 = "{faba6fb2-99f0-6b0c-c800-000000000e00}"
G2 = "{faba6fb2-99f8-6b0c-c900-000000000e00}"


class TestValidGuid(unittest.TestCase):

    def test_01_normal_guid_valid(self):
        self.assertTrue(valid_guid(G1))

    def test_02_none_invalid(self):
        self.assertFalse(valid_guid(None))

    def test_03_empty_invalid(self):
        self.assertFalse(valid_guid("   "))

    def test_04_all_zero_invalid(self):
        self.assertFalse(valid_guid("{00000000-0000-0000-0000-000000000000}"))


class TestCorrelation(unittest.TestCase):

    def test_01_complete_lifecycle(self):
        events = [
            ev(1, G1, 1, "2026-11-29T21:00:00Z"),
            ev(5, G1, 2, "2026-11-29T21:00:05Z"),
        ]
        corr, unc = correlate_processes(events)
        self.assertEqual(len(corr), 1)
        self.assertTrue(corr[0]["lifecycle_complete"])
        self.assertEqual(corr[0]["lifetime_seconds"], 5.0)
        self.assertEqual(unc, [])

    def test_02_pid_reuse_separated_by_guid(self):
        # same PID reused by two different processes (distinct GUIDs)
        events = [
            ev(1, G1, 1, "2026-11-29T21:00:00Z", pid=100),
            ev(5, G1, 2, "2026-11-29T21:00:01Z", pid=100),
            ev(1, G2, 3, "2026-11-29T22:00:00Z", pid=100),
            ev(5, G2, 4, "2026-11-29T22:00:02Z", pid=100),
        ]
        corr, _ = correlate_processes(events)
        self.assertEqual(len(corr), 2)  # not merged despite shared PID

    def test_03_null_guid_uncorrelated(self):
        events = [ev(3, None, 1, "2026-11-29T21:00:00Z", image=None)]
        corr, unc = correlate_processes(events)
        self.assertEqual(corr, [])
        self.assertEqual(len(unc), 1)

    def test_04_create_only_incomplete(self):
        events = [ev(1, G1, 1, "2026-11-29T21:00:00Z")]
        corr, _ = correlate_processes(events)
        self.assertFalse(corr[0]["lifecycle_complete"])
        self.assertTrue(corr[0]["has_create"])
        self.assertFalse(corr[0]["has_terminate"])

    def test_05_non_sysmon_ignored(self):
        events = [ev(4688, G1, 1, "2026-11-29T21:00:00Z", source="Windows Security")]
        corr, unc = correlate_processes(events)
        self.assertEqual(corr, [])
        self.assertEqual(unc, [])

    def test_06_multi_event_profile(self):
        events = [
            ev(1, G1, 1, "2026-11-29T21:00:00Z"),
            ev(3, G1, 2, "2026-11-29T21:00:02Z"),
            ev(5, G1, 3, "2026-11-29T21:00:04Z"),
        ]
        corr, _ = correlate_processes(events)
        self.assertEqual(corr[0]["event_count"], 3)
        self.assertEqual(corr[0]["event_ids"], [1, 3, 5])

    def test_07_summary_counts(self):
        events = [
            ev(1, G1, 1, "2026-11-29T21:00:00Z"),
            ev(5, G1, 2, "2026-11-29T21:00:01Z"),
            ev(1, G2, 3, "2026-11-29T22:00:00Z"),
            ev(3, None, 4, "2026-11-29T22:05:00Z", image=None),
        ]
        corr, unc = correlate_processes(events)
        s = summarize(corr, unc)
        self.assertEqual(s["correlated_processes"], 2)
        self.assertEqual(s["complete_lifecycles"], 1)
        self.assertEqual(s["create_only"], 1)
        self.assertEqual(s["uncorrelated_sysmon_events"], 1)


if __name__ == "__main__":
    unittest.main()
