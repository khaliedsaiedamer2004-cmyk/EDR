# Phase 06 — EDR Detection Engine: Implementation Report

**Status:** technically verified and ready for owner acceptance (not yet formally accepted).
**Scope:** authorized defensive lab only. A rule match is a benign observation for review, **not** a confirmed attack.
**Verified on:** live Kali `/home/kali/Project25`, Python 3.13.7, via VirtualBox Guest Control.

## 1. Objective
Turn the validated Windows telemetry dataset (Phase 05) into a defensive detection pipeline:
load → validate → match rules → classify severity → generate structured findings → correlate
behavior → analyse telemetry quality → persist to SQLite → evaluate coverage.

## 2. Original requirements addressed
Maps to rubric Criterion 1 (environment/instrumentation build) and the **defensive half** of
Criterion 8 (findings report inputs). Offensive criteria (2–7) are **out of our authorized scope**
and remain open in `docs/GAP-ANALYSIS.md` (instructor-approval register IA-1..IA-4). Defensive
simulation is **not** claimed to satisfy any offensive requirement.

## 3. Previous state
HEAD `a2e0780` = Phase 06.2 (event loader, 21 tests). Rule format (06.3) and rule engine (06.4)
existed **uncommitted**; 06.5–06.12 did not exist.

## 4. Architecture and data flow
```
datasets/windows/*.jsonl (frozen, SHA256-verified)
        │
        ▼
edr/core/event_loader.py      ── schema 1.0 validation, dedup ──► 342 valid events
        │
        ▼
edr/rules/rule_engine.py  ◄── config/edr/rules.json (6 rules, AND semantics, strict types)
        │  matches (78), unique events (76)
        ├────────────► edr/core/severity.py        (per-event max severity)
        ├────────────► edr/core/alert_generator.py (deterministic finding_id + runtime block)
        ├────────────► edr/correlation/correlation_engine.py (per-GUID process profiles)
        ├────────────► edr/evaluation/quality_analysis.py    (RF-02 attribution)
        ├────────────► edr/evaluation/experiment_eval.py     (coverage vs ground truth)
        └────────────► edr/storage/event_store.py            (SQLite: security_events + alerts)
        ▼
edr/pipeline.py  ── one consolidated JSON report
```

## 5. Files created (committed on Kali)
| File | Purpose | Commit |
|---|---|---|
| `tests/test_rule_engine.py` | 31 rule-engine tests | `d83599c` |
| `edr/core/severity.py` + `tests/test_severity.py` | severity ranking / max-per-event (13) | `95d6b99` |
| `edr/core/alert_generator.py` + tests | structured findings, deterministic id (11) | `95d6b99` |
| `edr/correlation/correlation_engine.py` + tests | per-GUID process correlation (11) | `8c309d7` |
| `edr/evaluation/quality_analysis.py` + tests | attribution/quality metrics (8) | `8c309d7` |
| `edr/storage/event_store.py` + tests | SQLite persistence (9) | `1b35fee` |
| `tests/fixtures/synthetic_detection_*.{jsonl,json}` + `tests/test_detection_controlled.py` | controlled synthetic detection (7) | `aaa5627` |
| `edr/evaluation/experiment_eval.py` + tests | coverage evaluation (5) | `aaa5627` |
| `edr/pipeline.py` + `tests/test_pipeline.py` | end-to-end orchestrator (5) | `9371896` |

Files modified: `config/edr/rules.json`, `edr/rules/rule_engine.py` (committed from the prior
uncommitted working tree), `.gitignore` (exclude generated Phase 06 findings).

## 6. Key functions
- `event_loader.load_events` — parses JSONL (utf-8-sig), validates 19 fields, dedups on (hostname, channel, record_id).
- `rule_engine.evaluate_condition` — strict `type(actual) is type(expected)` (so int `1` ≠ bool `True`); `is_null`; missing field → False.
- `rule_engine.evaluate_rule` — AND over conditions; disabled rule never matches.
- `severity.classify_events` — each unique event gets the **max** severity of its matching rules.
- `alert_generator.finding_id` — deterministic `P25F-` + sha256(rule_id|hostname|channel|record_id); runtime data (`generated_at`) kept in a separate block.
- `correlation_engine.correlate_processes` — groups Sysmon events by valid `process_guid` (PID-reuse-safe); null/zero GUID → uncorrelated (RF-02), never invented identity.
- `quality_analysis.analyze_quality` — network attribution completeness; reproduces RF-02.
- `event_store.persist` — FK-enforced, transactional, idempotent (dedup on event signature and (event_id, rule_name)).
- `experiment_eval.evaluate` — dataset match-rate + benign-activity rule coverage vs ground truth.
- `pipeline.run_pipeline` — chains all stages; rejects invalid datasets.

## 7. Commands executed (on Kali via Guest Control)
`.venv/bin/python -m unittest discover -s tests -p 'test_*.py'` (regression);
`-m edr.rules.rule_engine`, `-m edr.core.alert_generator`, `-m edr.correlation.correlation_engine`,
`-m edr.evaluation.quality_analysis`, `-m edr.evaluation.experiment_eval`,
`-m edr.storage.event_store --db /tmp/…`, `-m edr.pipeline …`. Dataset SHA256 checked before/after
every run; production DB hashed before/after persistence.

## 8. Test results (actual, final run on Kali)
**121 tests, all PASS** (`Ran 121 tests ... OK`).
| Suite | Tests | Suite | Tests |
|---|---:|---|---:|
| test_event_loader | 12 | test_correlation_engine | 11 |
| test_event_logger | 4 | test_quality_analysis | 8 |
| test_policy_engine | 5 | test_event_store | 9 |
| test_rule_engine | 31 | test_detection_controlled | 7 |
| test_severity | 13 | test_experiment_eval | 5 |
| test_alert_generator | 11 | test_pipeline | 5 |
| | | **Total** | **121** |

Positive, negative, and edge cases included (e.g. strict int/bool typing, null vs missing field,
duplicate rule IDs, disabled rules, FK enforcement, transaction rollback, idempotency, invalid input).

## 9. Expected vs actual (frozen 342-event dataset)
| Metric | Expected (owner/RF) | Actual (my run) | Result |
|---|---|---|---|
| Events / valid / invalid / dup | 342 / 342 / 0 / 0 | same | ✓ |
| Rule matches / unique events | 78 / 76 | 78 / 76 | ✓ |
| Category (monitoring/sec-review/data-quality) | 70 / 6 / 2 | same | ✓ |
| Severity by event (info/low/med) | — | 68 / 2 / 6 | derived |
| Correlated processes / complete lifecycles | — | 67 / 56 | derived |
| Network attribution (RF-02) | 7/9 = 0.7778 | 7/9 = 0.7778 | ✓ reproduced |
| Dataset match-rate | — | 76/342 = 0.2222 | derived |
| Ground-truth rule coverage | — | 3/8 = 0.375 | derived |

## 10. Validation & verification
- **Validation:** detection counts reproduce the owner's results and the saved evidence; RF-02 is
  reproduced exactly; severity-by-event (68/2/6) is independently hand-verified.
- **Verification:** code reviewed; strict-type and null semantics tested; DB `integrity_check=ok`,
  0 FK violations, 0 orphans; persistence idempotent; two alert runs byte-identical except
  `generated_at`; frozen datasets and production DB unmodified (SHA256 before/after).

## 11. Evidence locations (private, gitignored on Kali)
`evidence/phase06/`: `regression-tests.txt`, `rule-engine-results.txt`, `rule-engine-tests.txt`,
`alert-generator-results.txt`, `correlation-results.txt`, `quality-results.txt`,
`evaluation-results.txt`, `event-store-run1.txt`/`run2.txt`, `pipeline-results.txt`,
`dataset-integrity-pre/post.sha256`. `reports/phase06/`: `findings-experiment.json`,
`evaluation.json`, `pipeline-report.json`. These are **not** committed (derived from private telemetry).

## 12. Research findings
- RF-02 reproduced: records 377 and 498 (null image/guid/user) are the only unattributed network events.
- Benign-activity coverage 3/8: process-create, registry-value, network are observed by rules;
  process-terminate, file-create, registry-key-create, registry-rename, DNS are **sensor blind spots**.
- Defect fixed during Phase 06: `ground-truth.json` carries a UTF-8 BOM; the evaluator now reads utf-8-sig.

## 13. Limitations / remaining gaps
- Rules are exact-equality monitoring rules, not behavioral/threat signatures; severity is proposed, not calibrated.
- Correlation covers process lifecycle only; registry-rename multi-event correlation (RF-01) is **not** implemented (documented future work).
- Persistence demonstrated on a temporary DB only; populating `database/project25.db` is a migration that needs owner approval.
- Offensive rubric criteria (C2, Mimikatz, evasion, pivoting) remain out of scope — see GAP-ANALYSIS.
- Passing 121 tests proves tested behavior, not the absence of all defects or real attack-detection efficacy.

## 14. Acceptance checklist
- [x] 06.3 rule format · [x] 06.4 engine + 31 tests · [x] 06.5 severity · [x] 06.6 alerts ·
  [x] 06.7 correlation · [x] 06.8 quality · [x] 06.9 DB (temp) · [x] 06.10 controlled synthetic ·
  [x] 06.11 evaluation · [x] 06.12 end-to-end + docs
- [x] 121/121 tests pass · [x] results reproduced · [x] evidence saved · [x] datasets & prod DB intact
- [x] local commits (`d83599c`→`9371896`) · [ ] **owner acceptance (pending)**

## 15. Next checkpoint — Phase 07 prerequisites
Centralized logging. Prereq decisions: (a) populate the real SQLite DB (owner-approved migration)
or keep temp-DB demos; (b) log transport/format within the isolated lab; (c) resolve IA-1..IA-4 so
the report scope is fixed. Do not start Phase 07 until Phase 06 is accepted.

---

## 16. الشرح بالمصري (Teaching)
الهدف من Phase 06 إننا ناخد الـ telemetry اللي اتجمعت في Phase 05 ونبني عليها **EDR detection pipeline** دفاعي.

- **Event Loader (06.2):** بيقرأ الـ JSONL، يتأكد إن كل event فيه الـ 19 field، ويشيل الـ duplicates. أي data مش valid بترفض.
- **Rule Engine (06.3/06.4):** الـ `rules.json` فيه 6 قواعد. كل rule شروطه بتتطبّق بـ **AND**، والمقارنة **strict type** يعني `1` (int) مش بيساوي `True` (bool). النتيجة: 78 match على 76 event. ركّزنا إن الـ match ده **observation مش هجوم مؤكد**.
- **Severity (06.5):** لو event طابق أكتر من rule، بياخد **أعلى** severity. فطلّع 68 informational / 2 low / 6 medium على مستوى الـ event.
- **Alert Generation (06.6):** كل match بيتحوّل لـ finding ليه `finding_id` ثابت (hash)، والبيانات المتغيّرة زي وقت التشغيل اتحطّت في قسم `runtime` لوحدها، عشان الـ identity تفضل deterministic.
- **Correlation (06.7):** بنجمّع الـ Sysmon events حسب الـ `process_guid` (لأنه آمن ضد إعادة استخدام الـ PID). طلّع 67 process، 56 منهم lifecycle كامل (create + terminate). الـ events اللي GUID بتاعها null مابنربطهاش (ده نفس RF-02).
- **Quality (06.8):** قِسنا اكتمال الـ attribution للـ network events، وطلعنا **7 من 9 = 77.78%** بالظبط زي RF-02.
- **Database (06.9):** بنخزّن الـ events في `security_events` والـ findings في `alerts` بـ **foreign key** حقيقي، و**idempotent** (لو شغّلناه تاني مبيكرّرش)، و**transaction** (لو حصل error بيعمل rollback). شغّلناه على database مؤقت بس، ومـ لمسناش الـ database الأصلي.
- **Controlled Testing (06.10):** عملنا dataset **synthetic** واضح إنه مش حقيقي، وفيه case سلبي (logon) المفروض مايطابقش أي rule — وفعلاً ماطابقش.
- **Evaluation (06.11):** الـ match-rate = 76/342 = 0.2222، وتغطية القواعد للأنشطة الـ benign = 3 من 8. ده بيوضّح **blind spots** للـ sensor (مثلاً file create و DNS مفيهمش rule).
- **Pipeline (06.12):** ربطنا كل ده في أمر واحد بيطلّع report مجمّع.

### أسئلة مناقشة متوقعة + إجابات
1. **ليه strict type مهم في الـ matching؟** عشان في Python `True == 1`؛ لو مستخدمناش strict type، rule بتدوّر على `event_id == 1` ممكن تطابق قيمة boolean بالغلط. `type(actual) is type(expected)` بيمنع ده.
2. **ليه بتربط الـ correlation بالـ GUID مش الـ PID؟** الـ PID بيتعاد استخدامه، فممكن عمليتين مختلفتين يكون ليهم نفس الـ PID. الـ GUID فريد لكل process instance، فآمن.
3. **إيه الفرق بين الـ match والـ detection الحقيقي؟** الـ match معناه event طابق شرط benign؛ مش إثبات هجوم. 70 من الـ 78 informational monitoring.
4. **إزاي تضمن إن النتيجة reproducible؟** الـ dataset الـ SHA256 بتاعه ثابت، الـ engine deterministic، وشغّلته أكتر من مرة وطلّع نفس الرقم 78/76.
5. **إيه أكبر limitation؟** القواعد exact-equality monitoring مش threat signatures، والـ severity مقترحة مش معايرة، والجزء الهجومي من المشروع لسه بره الـ scope المصرّح بيه.
