# REQUIREMENTS-TRACEABILITY MATRIX

Source: *Advanced Penetration Testing — 25 Hands-On Challenge Projects*, CCY4202,
Dr. Mohamed Elhamahmy, Nov 2026. **Project 25: EDR and Advanced Egress Evasion Assessment**
(PDF pp. 129–133); report requirements Part IV (pp. 134–136); rubric Part V (pp. 136–142).

> **Critical framing.** In the PDF, Project 25 is an **offensive** assessment: the team *builds*
> the instrumented Windows target (telemetry + rules + egress proxy) and then *attacks* it with
> C2/evasion, closing with a dual-perspective report. Our team has chosen (see DECISIONS D-001) to
> execute only the **authorized defensive lab scope** of CLAUDE.md / MASTER_PROMPT. Therefore many
> original requirements map to our engineering phases only as the **build/defence side**, and the
> **offensive side is recorded as a gap requiring instructor approval** — never silently claimed as
> satisfied. Defensive simulation does NOT equal the offensive requirement.

## Status vocabulary
SATISFIED · PARTIAL · NOT-IMPLEMENTED · OUT-OF-SCOPE-NEEDS-INSTRUCTOR (offensive, outside our
authorized scope) · N/A.

## A. Rubric criteria (PDF Part V, Table 7 — total 100)
| Crit | Requirement (PDF) | Page | Marks | Offensive? | Our phase(s) | Implementation | Status |
|---|---|---|---:|---|---|---|---|
| 1 | Virtual Environment Preparation & Isolation: exact topology, verified isolation, snapshots, build log | 137–139 | 10 | build | 01,02,03 | 2-VM intnet `P25-LAB`, static IPs, snapshots, handoff docs | **PARTIAL** (isolation + target build done; PDF also expects Covenant/C2 host on Kali → not built) |
| 2 | Reconnaissance (passive & active); attack-surface diagram; no scope violations | 138–139 | 12 | yes (control mapping of proxy+sensor from attacker view) | 08,09 | egress policy + rules readable; no attacker-side recon performed | **NOT-IMPLEMENTED** / offensive part **NEEDS-INSTRUCTOR** |
| 3 | Vulnerability Scanning & Assessment: scanner + manual validation; CVSS v3.1 vectors | 139–140 | 12 | yes (sensor probing with payloads) | 09,10 | none; no CVSS findings produced | **NOT-IMPLEMENTED** |
| 4 | Exploitation & C2 Operations: Covenant Grunt, tuned profile, torn down | 131,139 | 16 | yes | 11,12 | none | **OUT-OF-SCOPE-NEEDS-INSTRUCTOR** |
| 5 | Post-Exploitation & Privilege Escalation: in-memory Mimikatz, measured alerts | 132,140 | 16 | yes | 12 | none (defensive detection side only, later) | **OUT-OF-SCOPE-NEEDS-INSTRUCTOR** |
| 6 | Pivoting & Lateral Movement: proven with before/after reachability | 140 | 12 | yes | — | none; lab is 2-host flat, no pivot segment | **OUT-OF-SCOPE-NEEDS-INSTRUCTOR** |
| 7 | Unsolved Challenge: rules injected mid-engagement; clean dump OR rigorous evasion/detection analysis | 133,140 | 8 | yes (either outcome scores) | 14 | none | **NEEDS-INSTRUCTOR** (defensive "analysis" outcome may be in-scope; confirm) |
| 8 | Professional Findings Report: 10 sections, CVSS v3.1, dual-perspective, replayable evidence | 134–136,141 | 14 | both | 13,14,18 | handoff docs + this matrix are inputs; no formal report yet | **PARTIAL** (defensive half feasible; offensive half blocked) |

## B. Environment-build sub-requirements (PDF p.129, "Virtual Environment Build")
| ID | Requirement | Page | Our status | Notes |
|---|---|---|---|---|
| B-1 | VIP-WKS01 Win10 @ 10.10.250.20 with `telemetry.ps1` + `rules.json` | 129 | **PARTIAL** | telemetry collectors + a Python `rules.json` engine exist; the PDF's *on-host* `C:\EdrSim\rules.json` + `telemetry.ps1` (attacker-readable sensor) are **ABSENT** on the Windows guest |
| B-2 | Rules detect: mimikatz strings, unencoded PS, winword→powershell spawn chains, encoded-command length | 129 | **NOT-IMPLEMENTED** | our 6 rules are benign monitoring (process/network/registry/audit), not the PDF's threat signatures |
| B-3 | Egress proxy allows 80/443, inspects callback User-Agent (blocks python-/meterpreter-like) | 129 | **PARTIAL** | proxy simulates allow/deny on port+method+UA-present, but does **not** inspect UA *string patterns* for tool signatures |
| B-4 | Low-priv entry: RDP as `vipuser/vipuser123` | 129 | **NOT-IMPLEMENTED** | `vipuser` referenced in docs, not verified |
| B-5 | Covenant on Kali, HTTPS listener :443, browser-like profile; snapshot `P25-READY` | 129 | **NOT-IMPLEMENTED** | offensive; snapshots named `*-NETWORK-READY` not `P25-READY` |

## C. Report & evidence standards (PDF Part IV)
| ID | Requirement | Page | Status |
|---|---|---|---|
| C-1 | 10-section report (title, exec summary, scope/RoE, methodology, findings, attack-path, diagrams, remediation, conclusion, appendices) | 134–135 | **NOT-IMPLEMENTED** (planned Phase 13/18) |
| C-2 | Every technical finding carries CVSS v3.1 base score + full vector | 135 | **NOT-IMPLEMENTED** (no findings yet) |
| C-3 | Evidence replayable: command output, timestamped screenshots, logs | 135–136 | **PARTIAL** (we keep executed evidence under `evidence/`) |
| C-4 | Signed Rules-of-Engagement naming targets/window/techniques | 4 (§1.5) | **NOT-IMPLEMENTED** — **owner action** |
| C-5 | Honest unsolved-challenge attempt log | 136 | **NOT-IMPLEMENTED** |

## D. What our completed engineering actually satisfies (team engineering decisions, not raw PDF reqs)
| Our deliverable | Maps to | Status | Basis |
|---|---|---|---|
| 2-VM isolated lab, static IPs, snapshots | Crit 1 | SATISFIED (defensive build) | MEASURED |
| Local HTTP egress policy simulator + 9 tests (Phase 04) | Crit 1/B-3 (partial) | SATISFIED as simulation | COMMITTED |
| Windows telemetry pipeline, 342-event frozen dataset, ground truth (Phase 05) | Crit 1 / evidence base | SATISFIED | COMMITTED + hashes MEASURED |
| EDR event loader + schema validation, 21 tests (06.2) | detection foundation | SATISFIED | COMMITTED + MEASURED |
| 6-rule detection format + matching engine (06.3/06.4), 31 tests | defensive sensor model | SATISFIED — reproduces 78/76 | COMMITTED `d83599c`, VERIFIED-REPRODUCED |
| Severity, alerts, correlation, quality, DB, evaluation, pipeline (06.5–06.12) | defensive detection pipeline | SATISFIED (defensive) — 121 tests; RF-02 reproduced | COMMITTED `95d6b99`..`9371896` |

Phase 06 is complete (defensive scope) and feeds the **defensive half** of Criterion 8. It does not
change the status of the offensive criteria (2–7), which remain OUT-OF-SCOPE-NEEDS-INSTRUCTOR.
See `docs/phase06/PHASE06-REPORT.md` and GAP-ANALYSIS.md (instructor-approval register).
