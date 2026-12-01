# PROJECT-STATE — Verified Checkpoint

**Last verification:** 2026-12-01, by live Guest Control inspection of both VMs plus host analysis.
**Verifier basis:** direct execution, not assumption. Every row below is marked with how it was established.

## Evidence legend
- **MEASURED** — I executed it this session and observed the result.
- **VERIFIED-REPRODUCED** — a previously reported result that I independently re-ran and reproduced.
- **COMMITTED** — present in Git history.
- **UNCOMMITTED** — exists in the live Kali working tree only; not in any commit.
- **ABSENT** — file/component does not exist.

## Authoritative source of truth
The **live Kali project** at `/home/kali/Project25` is authoritative until repository
synchronization is separately approved. The host copy `D:\EDR-Transfer\EDR` and GitHub
`c6d5c98` carry the **same committed source content** as Kali `HEAD` (differences are
CRLF/BOM only), but the host/GitHub history is a single squashed "Initial" commit while
Kali has the real 11-commit history. GitHub also still contains a full private-data backup
ZIP (remediation deferred — see DECISIONS).

## Environment (MEASURED via VBoxManage, this session)
| Item | Kali `khaled` | Windows `VIP-WKS01` |
|---|---|---|
| Guest Control auth | WORKS (user `kali`) | WORKS (user `vip-wks01\khaled saied`, local account) |
| IP / network | `10.10.250.5`, intnet `P25-LAB` only | `10.10.250.20`, intnet `P25-LAB` only |
| OS | Kali 6.12.38 / Python 3.13.7 (venv OK) | Windows 10 19045 / PowerShell 5.1.19041.3803 |
| Key services | — | Sysmon64 Running, EventLog Running |
| Sysmon config hash | — | `2560c7a3…024a63` (matches documented configured XML) |
| Snapshot | `P25-KALI-NETWORK-READY` | `P25-WINDOWS-NETWORK-READY` (+ CLEAN) |

Deviations from `docs/handoff/01`: clipboard + drag-and-drop are **bidirectional** on both
VMs (Windows also has clipboard file-transfer on); a transient shared folder
`EDR-Transfer → D:\EDR-Transfer` is still mapped on Kali. Not changed; reported only.
Non-admin `khaled saied` could not read the Security event-log channel (expected).

## Git (MEASURED on live Kali)
- `HEAD = a2e0780` "Add complete project documentation and collaborator onboarding guide".
- Working tree: `?? config/edr/` and `?? edr/rules/rule_engine.py` — **Phase 06.3/06.4 code is UNCOMMITTED.**
- 21/21 regression tests pass (MEASURED).

## Dataset integrity (MEASURED, sha256 on live Kali)
| Dataset | SHA256 | Matches frozen baseline? |
|---|---|---|
| telemetry-batch-v1.jsonl | `dc383c4a…525e` | yes |
| telemetry-experiment-v1.jsonl | `2a1bdf00…3648` | yes |
| telemetry-incremental-v2.jsonl | `50f3da60…f4f0` | yes |

## Phase 06 sub-phase status (verified)
All sub-phases implemented, tested and committed on Kali (`d83599c`→`9371896`); **121/121 tests pass**.
Status = technically verified, pending owner acceptance. Full detail in `docs/phase06/PHASE06-REPORT.md`.
| Sub-phase | Component | Status | Basis |
|---|---|---|---|
| 06.1 | Environment & architecture | **COMPLETE** | MEASURED |
| 06.2 | Event loader + schema validation (12 tests) | **COMPLETE** | COMMITTED + MEASURED |
| 06.3 | Rule format (`config/edr/rules.json`, 6 rules) | **COMPLETE** | COMMITTED `d83599c` |
| 06.4 | Rule matching engine + 31 tests | **COMPLETE** — reproduces 78/76 | COMMITTED `d83599c`, VERIFIED-REPRODUCED |
| 06.5 | Severity classification (`edr/core/severity.py`, 13 tests) | **COMPLETE** | COMMITTED `95d6b99` |
| 06.6 | Alert generation (`edr/core/alert_generator.py`, 11 tests) | **COMPLETE** | COMMITTED `95d6b99` |
| 06.7 | Behavioral correlation (`edr/correlation/correlation_engine.py`, 11) | **COMPLETE** | COMMITTED `8c309d7` |
| 06.8 | Telemetry quality analysis (`edr/evaluation/quality_analysis.py`, 8) | **COMPLETE** — reproduces RF-02 | COMMITTED `8c309d7` |
| 06.9 | Database integration (`edr/storage/event_store.py`, 9) | **COMPLETE (temp DB)** — prod DB migration needs approval | COMMITTED `1b35fee` |
| 06.10 | Controlled detection testing (synthetic fixture, 7) | **COMPLETE** | COMMITTED `aaa5627` |
| 06.11 | Experimental evaluation (`edr/evaluation/experiment_eval.py`, 5) | **COMPLETE** | COMMITTED `aaa5627` |
| 06.12 | End-to-end pipeline (`edr/pipeline.py`, 5) + documentation | **COMPLETE** | COMMITTED `9371896` |

## Rule engine result — INDEPENDENTLY REPRODUCED (MEASURED this session on live Kali)
Command: `.venv/bin/python -m edr.rules.rule_engine datasets/windows/telemetry-experiment-v1.jsonl`
| Metric | Owner-reported | My live run | Match |
|---|---:|---:|:--:|
| Events evaluated | 342 | 342 | ✓ |
| Rules loaded / enabled | 6 / 6 | 6 / 6 | ✓ |
| Total rule matches | 78 | 78 | ✓ |
| Unique matched events | 76 | 76 | ✓ |
| monitoring / security_review / data_quality | 70 / 6 / 2 | 70 / 6 / 2 | ✓ |
Per-rule: R001=56, R002=9, R003=2, R004=5, R005=1, R006=5. Matches committed evidence file byte-for-byte.
The engine is deterministic (no randomness); one reproduction + the saved evidence + two owner runs agree.

## Exact resume checkpoint
**Phase 06 is COMPLETE (technically verified, pending owner acceptance).** Kali HEAD `9371896`.
Next is **Phase 07 (centralized logging)** — do not start until Phase 06 is accepted. Phase 07
prerequisites and open decisions are listed in `docs/phase06/PHASE06-REPORT.md §15` and the
instructor-approval register in `docs/GAP-ANALYSIS.md`.

## Access mechanism (for a future session)
Credential files: `%USERPROFILE%\p25-gc\{kali,win}.pw` (ACL-locked to the host user; created
from owner-supplied passwords; **owner to rotate after use**). Guest Control pattern that works
on VBox 7.1: `copyto` a script into the guest, then `run --exe <interpreter> … -- <scriptpath>`.
Note argv quirk: args after `--` begin at argv[1] (exe is argv[0] automatically); passing
command strings with spaces inline gets word-split, so always transfer a script file.
