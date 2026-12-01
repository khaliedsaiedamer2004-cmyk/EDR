import json
import unittest
import tempfile
from pathlib import Path

from edr.rules.rule_engine import (
    load_rules,
    evaluate_condition,
    evaluate_rule,
    evaluate_events,
)


def sample_event(**overrides):
    event = {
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
        "event_data": {},
    }
    event.update(overrides)
    return event


def rule(**overrides):
    base = {
        "id": "P25-RTEST",
        "name": "Test Rule",
        "description": "Test rule description.",
        "enabled": True,
        "category": "monitoring",
        "severity": "informational",
        "conditions": [
            {"field": "source", "operator": "equals", "value": "Sysmon"},
            {"field": "event_id", "operator": "equals", "value": 1},
        ],
    }
    base.update(overrides)
    return base


def write_rules(rules):
    directory = tempfile.mkdtemp()
    path = Path(directory) / "rules.json"
    path.write_text(
        json.dumps({"version": "1.0", "rules": rules}),
        encoding="utf-8",
    )
    return path


class TestRuleSchema(unittest.TestCase):
    """Phase 06.3 rule-format validation (load_rules)."""

    def test_01_valid_document_loads(self):
        rules = load_rules(write_rules([rule()]))
        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0]["id"], "P25-RTEST")

    def test_02_unsupported_version(self):
        directory = tempfile.mkdtemp()
        path = Path(directory) / "rules.json"
        path.write_text(
            json.dumps({"version": "2.0", "rules": [rule()]}),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            load_rules(path)

    def test_03_document_not_object(self):
        directory = tempfile.mkdtemp()
        path = Path(directory) / "rules.json"
        path.write_text(json.dumps([rule()]), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_rules(path)

    def test_04_empty_rule_list(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([]))

    def test_05_duplicate_rule_id(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([rule(), rule()]))

    def test_06_blank_required_field(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([rule(name="   ")]))

    def test_07_missing_required_field(self):
        bad = rule()
        del bad["description"]
        with self.assertRaises(ValueError):
            load_rules(write_rules([bad]))

    def test_08_enabled_not_boolean(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([rule(enabled="true")]))

    def test_09_invalid_severity(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([rule(severity="urgent")]))

    def test_10_invalid_category(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([rule(category="offensive")]))

    def test_11_empty_conditions(self):
        with self.assertRaises(ValueError):
            load_rules(write_rules([rule(conditions=[])]))

    def test_12_unknown_condition_field(self):
        bad = rule(conditions=[
            {"field": "not_a_field", "operator": "equals", "value": 1}
        ])
        with self.assertRaises(ValueError):
            load_rules(write_rules([bad]))

    def test_13_unsupported_operator(self):
        bad = rule(conditions=[
            {"field": "event_id", "operator": "greater_than", "value": 1}
        ])
        with self.assertRaises(ValueError):
            load_rules(write_rules([bad]))

    def test_14_equals_missing_value(self):
        bad = rule(conditions=[
            {"field": "event_id", "operator": "equals"}
        ])
        with self.assertRaises(ValueError):
            load_rules(write_rules([bad]))

    def test_15_is_null_needs_no_value(self):
        good = rule(conditions=[
            {"field": "image", "operator": "is_null"}
        ])
        rules = load_rules(write_rules([good]))
        self.assertEqual(len(rules), 1)


class TestConditionMatching(unittest.TestCase):
    """Phase 06.4 condition-level semantics (evaluate_condition)."""

    def test_01_equals_true(self):
        cond = {"field": "source", "operator": "equals", "value": "Sysmon"}
        self.assertTrue(evaluate_condition(sample_event(), cond))

    def test_02_equals_false_on_value(self):
        cond = {"field": "source", "operator": "equals", "value": "Windows Security"}
        self.assertFalse(evaluate_condition(sample_event(), cond))

    def test_03_equals_strict_type_int_vs_bool(self):
        # event_id is int 1; a rule value of True must NOT match (bool is not int here)
        cond = {"field": "event_id", "operator": "equals", "value": True}
        self.assertFalse(evaluate_condition(sample_event(event_id=1), cond))

    def test_04_equals_strict_type_bool_event(self):
        cond = {"field": "event_id", "operator": "equals", "value": 1}
        self.assertFalse(evaluate_condition(sample_event(event_id=True), cond))

    def test_05_missing_field_is_false(self):
        event = sample_event()
        del event["image"]
        cond = {"field": "image", "operator": "is_null"}
        self.assertFalse(evaluate_condition(event, cond))

    def test_06_is_null_true(self):
        cond = {"field": "image", "operator": "is_null"}
        self.assertTrue(evaluate_condition(sample_event(image=None), cond))

    def test_07_is_null_false_when_present(self):
        cond = {"field": "image", "operator": "is_null"}
        self.assertFalse(evaluate_condition(sample_event(image="x.exe"), cond))

    def test_08_unsupported_operator_raises(self):
        cond = {"field": "image", "operator": "regex", "value": ".*"}
        with self.assertRaises(ValueError):
            evaluate_condition(sample_event(), cond)


class TestRuleEvaluation(unittest.TestCase):
    """Phase 06.4 rule-level AND semantics and enabled flag."""

    def test_01_all_conditions_match(self):
        self.assertTrue(evaluate_rule(sample_event(event_id=1), rule()))

    def test_02_and_semantics_one_fails(self):
        # source matches but event_id does not -> AND fails
        self.assertFalse(evaluate_rule(sample_event(event_id=3), rule()))

    def test_03_disabled_rule_never_matches(self):
        self.assertFalse(evaluate_rule(sample_event(event_id=1), rule(enabled=False)))


class TestEventEvaluation(unittest.TestCase):
    """Phase 06.4 corpus-level counting (evaluate_events) on hand-computed fixtures."""

    def test_01_single_match(self):
        events = [sample_event(event_id=1, record_id=1)]
        matches = evaluate_events(events, [rule()])
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["rule_id"], "P25-RTEST")

    def test_02_no_match(self):
        events = [sample_event(event_id=3, record_id=1)]
        self.assertEqual(evaluate_events(events, [rule()]), [])

    def test_03_one_event_two_rules_two_matches(self):
        r1 = rule(id="R-A")
        r2 = rule(id="R-B")  # same conditions, different id
        events = [sample_event(event_id=1, record_id=1)]
        matches = evaluate_events(events, [r1, r2])
        self.assertEqual(len(matches), 2)
        self.assertEqual({m["rule_id"] for m in matches}, {"R-A", "R-B"})

    def test_04_matched_fields_recorded(self):
        events = [sample_event(event_id=1, record_id=1)]
        matches = evaluate_events(events, [rule()])
        self.assertEqual(
            matches[0]["matched_fields"],
            {"source": "Sysmon", "event_id": 1},
        )

    def test_05_hand_computed_corpus(self):
        # 3 Sysmon id=1, 1 Sysmon id=3, 1 Security id=4688
        events = [
            sample_event(event_id=1, record_id=1),
            sample_event(event_id=1, record_id=2),
            sample_event(event_id=1, record_id=3),
            sample_event(event_id=3, record_id=4),
            sample_event(source="Windows Security", channel="Security",
                         event_id=4688, record_id=5),
        ]
        proc_rule = rule(id="PROC")  # Sysmon + event_id 1 -> 3 matches
        matches = evaluate_events(events, [proc_rule])
        self.assertEqual(len(matches), 3)


if __name__ == "__main__":
    unittest.main()
