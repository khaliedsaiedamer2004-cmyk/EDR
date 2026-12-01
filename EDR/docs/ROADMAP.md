# ROADMAP

Two structures kept deliberately distinct (per owner instruction and MASTER_PROMPT §4):
- **Engineering roadmap** (18 phases) — our execution sequence.
- **Academic rubric** (8 criteria, 100 pts) — how the PDF grades. Linked via REQUIREMENTS-TRACEABILITY.md.

The roadmap is NOT discarded; it is annotated with the rubric criteria each phase feeds and with scope flags.

## Engineering phases
| Phase | Title | Status | Feeds rubric crit | Scope |
|---|---|---|---|---|
| 00 | Project preparation & requirements understanding | COMPLETE | all | defensive |
| 01 | Virtual environment setup | COMPLETE | 1 | defensive |
| 02 | Network configuration & isolation | COMPLETE | 1 | defensive |
| 03 | Service architecture & integration | COMPLETE | 1 | defensive |
| 04 | Egress policy & firewall assessment | COMPLETE (simulation) | 1,3,B-3 | defensive |
| 05 | Windows telemetry collection | COMPLETE | 1, evidence base | defensive |
| 06 | **EDR detection engine** | **COMPLETE (verified, pending acceptance)** — Kali `9371896`, 121 tests | 1,2,3,8-def | defensive |
| 07 | Centralized logging | PENDING | 8 | defensive |
| 08 | Authorized lab asset & security-control inventory | PENDING | 2 (def half) | defensive |
| 09 | Defensive sensor coverage assessment | PENDING | 2,3 (def half) | defensive |
| 10 | Vulnerability assessment & remediation analysis | PENDING | 3 | def; CVSS needs real findings → IA |
| 11 | Benign communication monitoring assessment | PENDING | 4 (def counterpart) | defensive; offensive C2 = IA |
| 12 | Synthetic security-event detection assessment | PENDING | 5 (def counterpart) | synthetic fixtures only; Mimikatz = IA |
| 13 | Experimental dataset & quantitative analysis | PENDING | 3,8 | defensive |
| 14 | Research challenge & limitations | PENDING | 7 | def analysis outcome; IA-2 |
| 15 | Security hardening & reassessment | PENDING | 8 | defensive |
| 16 | Dashboard (if applicable) | OPTIONAL | 8 | defensive |
| 17 | Automation | PENDING | — | defensive |
| 18 | Integration testing & final demonstration + report | PENDING | 8 | defensive |

## Phase 06 sub-phase plan (DONE)
All sub-phases complete and committed on Kali; 121/121 tests pass. Evidence in `evidence/phase06/`
(gitignored). See `docs/phase06/PHASE06-REPORT.md` for the full table, results and limitations.
| Sub | Commit | Tests added |
|---|---|---|
| 06.4a/b rule tests + commit | `d83599c` | 31 |
| 06.5 severity · 06.6 alerts | `95d6b99` | 13 + 11 |
| 06.7 correlation · 06.8 quality | `8c309d7` | 11 + 8 |
| 06.9 DB persistence (temp) | `1b35fee` | 9 |
| 06.10 controlled · 06.11 evaluation | `aaa5627` | 7 + 5 |
| 06.12 pipeline + docs | `9371896` | 5 |

### Known deferral carried out of Phase 06
- Registry-rename multi-event correlation (RF-01) not implemented — documented future work.
- Populating the production `database/project25.db` — needs owner-approved migration.

## Immediate next task
Phase 06 complete and committed (`d83599c`→`9371896`, 121 tests). **Awaiting owner acceptance of
Phase 06.** After acceptance → Phase 07 (centralized logging); see PHASE06-REPORT §15 for prereqs.

## Known sequencing dependencies
- 06.6 alert generation depends on 06.5 severity + 06.9 storage schema decision.
- 07 centralized logging depends on 06.6 output format.
- 13/18 report depends on 06.11 metrics and IA-1/IA-3 scope resolution.
