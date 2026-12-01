# GAP-ANALYSIS and Instructor-Approval Register

Derived from REQUIREMENTS-TRACEABILITY.md. Gaps are grouped by whether they are closable
within our authorized defensive scope, or require an explicit academic decision.

## Category 1 — Engineering gaps (ALL CLOSED in Phase 06, Kali `d83599c`→`9371896`)
| Gap | Resolution | Status |
|---|---|---|
| G-01 | `tests/test_rule_engine.py` (31 tests) added | **CLOSED** `d83599c` |
| G-02 | 06.3/06.4 committed | **CLOSED** `d83599c` |
| G-03 | `edr/core/severity.py` + 13 tests | **CLOSED** `95d6b99` |
| G-04 | `edr/core/alert_generator.py` + `event_store.py` populate alerts | **CLOSED** `95d6b99`/`1b35fee` |
| G-05 | process-lifecycle correlation (GUID-based) | **CLOSED (partial)** `8c309d7` — registry-rename (RF-01) correlation remains future work (G-12) |
| G-06 | `edr/evaluation/quality_analysis.py` + 8 tests; reproduces RF-02 | **CLOSED** `8c309d7` |
| G-07 | `edr/storage/event_store.py`: FK, transactional, idempotent (temp DB) | **CLOSED** `1b35fee` |
| G-08 | synthetic fixture + `test_detection_controlled.py` | **CLOSED** `aaa5627` |
| G-09 | `edr/evaluation/experiment_eval.py` coverage metrics | **CLOSED** `aaa5627` |
| G-10 | `docs/phase06/PHASE06-REPORT.md` + updated persistent docs | **CLOSED** `9371896` |
| G-11 | MASTER_PROMPT filename-case | **CLOSED** (host CLAUDE.md) |
| G-12 | Registry-rename multi-event correlation (RF-01) not implemented | **OPEN** — documented future work |
| G-13 | Production `database/project25.db` not populated (needs approved migration) | **OPEN** — owner approval |

## Category 2 — Defensive-measurement counterparts of offensive requirements (likely in-scope, confirm)
These re-express an offensive requirement as a **benign/synthetic defensive** experiment. They do
**not** satisfy the original offensive requirement; they produce the *defensive half* of the
dual-perspective report. **Needs instructor confirmation that the defensive interpretation earns credit.**
| Gap | Offensive requirement | Proposed benign defensive counterpart |
|---|---|---|
| G-20 | Crit 2 recon / control mapping | Document the sensor's own detection surface from the defender's side: which event IDs each rule sees, coverage map |
| G-21 | Crit 3 sensor probing with payloads | Run **clearly-labeled synthetic** benign fixtures (no real malware/strings) through the engine; measure which rules fire and quantify gaps |
| G-22 | Crit 7 unsolved challenge | Produce the "rigorous quantified detection analysis + proposed sensor improvements" outcome the PDF explicitly accepts (p.133 Hint 3) — without performing the evasion |
| G-23 | Crit 8 dual-perspective report (defensive half) | Telemetry gaps, detection latency discussion, recommended sensor additions (module-load, AMSI, LSASS handle auditing) |

## Category 3 — Out of our authorized scope; require explicit instructor approval + signed RoE
Recorded so they stay visible; **not** to be built under current CLAUDE.md scope.
| Gap | Requirement | Page | Why blocked |
|---|---|---|---|
| G-30 | Covenant Grunt deployment / HTTPS C2 listener | 129,131 | offensive C2; CLAUDE.md forbids unauthorized C2 channels |
| G-31 | In-memory Mimikatz credential dumping | 132 | offensive credential access |
| G-32 | Payload obfuscation / egress UA evasion | 130–132 | detection-evasion of a security control |
| G-33 | Privilege escalation & lateral movement/pivoting | 140 | offensive; also no pivot segment in lab topology |
| G-34 | Real CVSS-scored exploitation findings | 135 | depend on G-30..G-33 |

## Instructor-Approval Register (owner to resolve with Dr. Elhamahmy)
| # | Decision needed | Blocks |
|---|---|---|
| IA-1 | Does our team own the **defensive** side of P25 while another team/phase does offensive, or must we perform the full offensive chain? | Category 3, final grade mapping |
| IA-2 | Will the **defensive-analysis** outcome of the unsolved challenge (PDF p.133) earn Crit 7 credit for us? | G-22 |
| IA-3 | Is a dual-perspective report with the offensive half marked "not performed (scope)" acceptable, or is it an automatic fail on Crit 4–6? | G-23, grade |
| IA-4 | Signed Rules-of-Engagement required before any further lab work (PDF §1.5) | all lab work |

## Honesty constraints (from MASTER_PROMPT §3,§7 and PDF §5.4)
- Do not claim benign simulation satisfies an offensive requirement.
- Do not invent CVSS scores, exploitation outcomes, or evidence.
- Passing unit tests proves tested behavior only, not detection effectiveness.
- No awarded-mark estimates without instructor confirmation of scope.
