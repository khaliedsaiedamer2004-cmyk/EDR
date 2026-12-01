# 07 — Status, scoring evidence and limitations

Status reference: 30 November 2026, after verified Phase 06.2 tests. This is a local implementation roadmap, not a claim that all original course requirements or scoring criteria have been satisfied. Review the official project guide and instructor approval separately.

| Phase | Status | Evidence / limitation |
|---|---|---|
| 01 Virtual environment | Local setup verified | Exact hardware and media manifest incomplete |
| 02 Network and isolation | Local setup verified | Static internal IPs, previous two-way ping and no default IPv4 route; recheck after reboot |
| 03 Service architecture | Local implementation verified | SQLite schema and integrity check |
| 04 Egress policy assessment | Local simulator verified | 9 tests; historical 4 decisions; no true forward proxy, enforced gateway or HTTPS inspection |
| 05 Windows telemetry | Local implementation verified | 342 records, 19 fields, no structural errors or duplicates; 6/8 full benign test passes, 2 partial |
| 06 EDR detection engine | 06.1–06.2 verified | 12 loader tests, 21 regression tests; 06.3–06.4 implementation unconfirmed |
| 07 Centralized logging | Pending | No live centralized pipeline verified |
| 08 Reconnaissance/control mapping | Pending | Authorized lab scope only |
| 09 Scanning/sensor assessment | Pending | Authorized lab scope only |
| 10 Vulnerability assessment | Pending | Authorized lab scope only |
| 11 Communication assessment | Pending | Defensive benign simulations proposed; course equivalence not established |
| 12 Post-activity detection assessment | Pending | Synthetic defensive evaluation proposed; course equivalence not established |
| 13 Experimental analysis | Pending | Historical Phase 05 results available; final evaluation not complete |
| 14 Unsolved challenge | Pending | Quantitative limitations documented, final analysis pending |
| 15 Hardening and reassessment | Pending | No final reassessment yet |
| 16 Dashboard | Pending/optional | No verified dashboard |
| 17 Automation | Pending | Collector scripts exist; end-to-end automation pending |
| 18 Integration testing/demo | Pending | Final demo not yet accepted |

## Historical Phase 05 event distribution

| Source | ID | Count |
|---|---:|---:|
| Windows Security | 4689 | 65 |
| Windows Security | 4688 | 61 |
| Sysmon | 5 | 59 |
| Sysmon | 1 | 56 |
| Sysmon | 11 | 35 |
| Sysmon | 22 | 16 |
| Windows Security | 5156 | 9 |
| Sysmon | 3 | 9 |
| Windows Security | 4624 | 8 |
| Windows Security | 4672 | 8 |
| Windows Security | 4719 | 5 |
| Sysmon | 12 | 5 |
| Sysmon | 13 | 5 |
| Sysmon | 16 | 1 |

## Confirmed historical commits (owner must verify current HEAD)

- `c87954d` Exclude local telemetry artifacts from version control.
- `2b56f8c` Complete Phase 05 Windows telemetry collection and validation.
- `6bc9edc` Implement network event database integration.
- `c3fe2e7` Implement persistent network event logging.
- `d906c79` Implement local policy service and unit tests.

The last confirmed Git status before Phase 06.2 staging was `?? edr/` and `?? tests/test_event_loader.py`. No subsequent commit or remote push is verified by this handoff. Source files, not reconstructed copies, must be committed from the owner VM.

## Reporting rules

Keep expected and observed results distinct. A structurally valid dataset is not proof of full monitoring coverage. A rule match is not an attack. Missing attribution does not prove evasion. Timestamp difference is not detection latency. A local policy simulator is not a forced egress gateway. Instructor approval of modified architecture and benign alternatives is not established. Preserve supporting evidence and avoid overclaiming the grade or project completion.
