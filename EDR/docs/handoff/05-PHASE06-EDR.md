# 05 — Phase 06: defensive EDR prototype

## 06.1 and 06.2: verified local state

The architecture is an offline Python pipeline. The 19 required normalized fields are `schema_version`, `timestamp`, `collected_at`, `hostname`, `source`, `channel`, `event_id`, `record_id`, `event_type`, `process_id`, `process_guid`, `image`, `command_line`, `parent_image`, `user`, `source_ip`, `destination_ip`, `destination_port`, `event_data`.

```bash
cd ~/Project25
source .venv/bin/activate
python -m py_compile edr/core/event_loader.py
timeout 10s python -u -m edr.core.event_loader datasets/windows/telemetry-batch-v1.jsonl
timeout 10s python -u -m edr.core.event_loader datasets/windows/telemetry-incremental-v2.jsonl
timeout 10s python -u -m edr.core.event_loader datasets/windows/telemetry-experiment-v1.jsonl
```

Run each command separately; wait for the prompt. Use `Ctrl+Q` if terminal flow control was paused, `Ctrl+C` to interrupt a stuck command, and a new terminal if needed. Copy only commands, never the expected output or shell prompt. Do not reinitialize the VM because a terminal is unresponsive.

| Frozen dataset | Valid | Sysmon | Security | Invalid / duplicate |
|---|---:|---:|---:|---:|
| telemetry-batch-v1.jsonl | 200 | 100 | 100 | 0 / 0 |
| telemetry-incremental-v2.jsonl | 218 | 115 | 103 | 0 / 0 |
| telemetry-experiment-v1.jsonl | 342 | 186 | 156 | 0 / 0 |

Loader: parses JSONL, validates schema 1.0, required fields, data types, positive event/record IDs, nullable values, timestamps and port bounds; deduplicates by hostname/channel/record ID. Preserves originals. It does not prove data completeness or handle all log resets. The CLI rejects input with invalid/duplicate records. It is not real-time detection.

```bash
python -m unittest discover -s tests -p 'test_event_loader.py' -v
python -m unittest discover -s tests -p 'test_*.py' -v
```

Historical verified: 12/12 loader tests; full 21/21 regression tests. Evidence: `evidence/phase06/event-loader-validation.txt`, `evidence/phase06/regression-tests.txt` (private). The last observed Git status had untracked `edr/` and `tests/test_event_loader.py`; a commit command was provided later but completion was not confirmed. The owner must stage and commit actual files before sharing.

## 06.3 and 06.4: instructions supplied, implementation not yet confirmed

Expected files: `config/edr/rules.json` and `edr/rules/rule_engine.py`. Check the actual source tree; do not claim completion if absent. Initial proposed JSON v1 rules use strict equality and explicit null checks with AND semantics, configurable enabled flag, categories and severity. Rule IDs:

| ID | Name | Category | Severity | Predicted matches (frozen dataset) |
|---|---|---|---|---:|
| P25-R001 | Process Creation Observed | monitoring | informational | 56 |
| P25-R002 | Network Connection Observed | monitoring | informational | 9 |
| P25-R003 | Missing Process Attribution (image only) | data_quality | low | 2 |
| P25-R004 | Audit Policy Changed | security_review | medium | 5 |
| P25-R005 | Sysmon Configuration Changed | security_review | medium | 1 |
| P25-R006 | Registry Value Modified | monitoring | informational | 5 |

Predicted 78 rule matches and 76 unique matched events, because the two missing-image network records also match the general network rule. These are predictions, not verified detections or attack counts. If the files exist, run:

```bash
python -m json.tool config/edr/rules.json > /dev/null
python -m py_compile edr/rules/rule_engine.py
timeout 15s python -u -m edr.rules.rule_engine datasets/windows/telemetry-experiment-v1.jsonl
```

Add unit tests for rule syntax, duplicate IDs, disabled rules, null versus missing fields, strict equality, AND conditions and multiple matches. Do not treat ordinary monitoring or administrative activity as confirmed malicious behavior. Current rule severity is proposed, not calibrated.

## Remaining subphases (pending)

06.5 severity classification; 06.6 structured findings; 06.7 behavioral correlation; 06.8 quality handling; 06.9 SQLite integration; 06.10 controlled testing; 06.11 experimental evaluation; 06.12 final verification and documentation.

Use separate test fixtures clearly labeled synthetic. Correlate only with defensible identifiers and timestamps; do not assume a null or zero GUID identifies a process, and account for PID reuse. A quality finding is not evidence of malicious activity. Preserve raw evidence and distinguish benign observation, security review and actual detection evaluation. Do not silently turn synthetic outcomes into real attack results.
