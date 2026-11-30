import json
import unittest
import tempfile
from pathlib import Path

from edr.core.event_loader import load_events, validate_event


def sample_event():
    return {
        "schema_version": "1.0",
        "timestamp": "2026-11-30T10:00:00Z",
        "collected_at": "2026-11-30T10:00:01Z",
        "hostname": "TEST-ENDPOINT",
        "source": "Sysmon",
        "channel": "Microsoft-Windows-Sysmon/Operational",
        "event_id": 1,
        "record_id": 100,
        "event_type": "process_creation",
        "process_id": 1234,
        "process_guid": None,
        "image": "notepad.exe",
        "command_line": None,
        "parent_image": None,
        "user": None,
        "source_ip": None,
        "destination_ip": None,
        "destination_port": None,
        "event_data": {}
    }


class TestEventLoader(unittest.TestCase):

    def test_01_valid_event(self):
        self.assertIsNone(validate_event(sample_event()))

    def test_02_missing_field(self):
        event = sample_event()
        del event["hostname"]
        self.assertIsNotNone(validate_event(event))

    def test_03_invalid_integer(self):
        event = sample_event()
        event["event_id"] = "1"
        self.assertIsNotNone(validate_event(event))

    def test_04_nullable_fields(self):
        event = sample_event()
        event["image"] = None
        event["user"] = None
        self.assertIsNone(validate_event(event))

    def test_05_invalid_timestamp(self):
        event = sample_event()
        event["timestamp"] = "invalid-date"
        self.assertIsNotNone(validate_event(event))

    def test_06_invalid_schema(self):
        event = sample_event()
        event["schema_version"] = "99.0"
        self.assertIsNotNone(validate_event(event))

    def test_07_duplicate_events(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.jsonl"
            event = json.dumps(sample_event())

            path.write_text(
                event + "\n" + event + "\n",
                encoding="utf-8"
            )

            result = load_events(path)["statistics"]
            self.assertEqual(result["valid_events"], 1)
            self.assertEqual(result["duplicate_events"], 1)

    def test_08_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.jsonl"

            path.write_text(
                "{broken-json}\n",
                encoding="utf-8"
            )

            result = load_events(path)["statistics"]
            self.assertEqual(result["invalid_events"], 1)

    def test_09_multiple_events(self):
        first = sample_event()
        second = sample_event()
        second["record_id"] = 101

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.jsonl"

            path.write_text(
                json.dumps(first) + "\n"
                + json.dumps(second) + "\n",
                encoding="utf-8"
            )

            result = load_events(path)["statistics"]
            self.assertEqual(result["valid_events"], 2)

    def test_10_invalid_port(self):
        event = sample_event()
        event["destination_port"] = 70000
        self.assertIsNotNone(validate_event(event))

    def test_11_boolean_integer(self):
        event = sample_event()
        event["event_id"] = True
        self.assertIsNotNone(validate_event(event))

    def test_12_missing_timezone(self):
        event = sample_event()
        event["timestamp"] = "2026-11-30T10:00:00"
        self.assertIsNotNone(validate_event(event))


if __name__ == "__main__":
    unittest.main()
