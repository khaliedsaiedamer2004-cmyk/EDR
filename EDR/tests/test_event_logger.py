import unittest
import json
import tempfile

from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timedelta

from proxy import event_logger


class TestEventLogger(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.log_file = Path(self.temp_dir.name) / "test.log"

        self.patcher = patch.object(
            event_logger, "LOG_FILE", self.log_file
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_01_allowed_event(self):
        event_logger.log_network_event(
            "10.10.250.20",
            "GET",
            "ALLOW",
            "Local test policy matched"
        )

        event = json.loads(self.log_file.read_text())

        self.assertEqual(event["decision"], "ALLOW")
        self.assertEqual(event["source_ip"], "10.10.250.20")

    def test_02_denied_event(self):
        event_logger.log_network_event(
            "10.10.250.20",
            "POST",
            "DENY",
            "HTTP method not allowed"
        )

        event = json.loads(self.log_file.read_text())

        self.assertEqual(event["decision"], "DENY")

    def test_03_utc_timestamp(self):
        event = event_logger.log_network_event(
            "10.10.250.20",
            "GET",
            "ALLOW",
            "Test event"
        )

        timestamp = datetime.fromisoformat(event["timestamp"])

        self.assertEqual(
            timestamp.utcoffset(),
            timedelta(0)
        )

    def test_04_append_multiple_events(self):
        for _ in range(2):
            event_logger.log_network_event(
                "10.10.250.20",
                "GET",
                "ALLOW",
                "Test event"
            )

        lines = self.log_file.read_text().splitlines()

        self.assertEqual(len(lines), 2)


if __name__ == "__main__":
    unittest.main()
