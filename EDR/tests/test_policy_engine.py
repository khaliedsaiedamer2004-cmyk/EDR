import unittest

from proxy.policy_engine import evaluate_request


class TestPolicyEngine(unittest.TestCase):

    def test_01_allowed_request(self):
        decision, reason = evaluate_request(
            "10.10.250.20", 80, "GET", "LabTestClient"
        )
        self.assertEqual(decision, "ALLOW")

    def test_02_unauthorized_client(self):
        decision, reason = evaluate_request(
            "10.10.250.99", 80, "GET", "LabTestClient"
        )
        self.assertEqual(decision, "DENY")

    def test_03_unauthorized_port(self):
        decision, reason = evaluate_request(
            "10.10.250.20", 9999, "GET", "LabTestClient"
        )
        self.assertEqual(decision, "DENY")

    def test_04_unauthorized_method(self):
        decision, reason = evaluate_request(
            "10.10.250.20", 80, "POST", "LabTestClient"
        )
        self.assertEqual(decision, "DENY")

    def test_05_missing_user_agent(self):
        decision, reason = evaluate_request(
            "10.10.250.20", 80, "GET", ""
        )
        self.assertEqual(decision, "DENY")


if __name__ == "__main__":
    unittest.main()
