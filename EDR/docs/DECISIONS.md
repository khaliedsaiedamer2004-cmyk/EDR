# DECISIONS LOG

Append-only record of decisions affecting scope, architecture, and process. Newest first.

## D-006 — Phase 06 completed within defensive scope; two items deferred (2026-12-01)
Phase 06.4–06.12 implemented, tested (121 passing), and committed on Kali (`d83599c`→`9371896`).
Two items were intentionally deferred rather than done sloppily:
(1) registry-rename multi-event correlation (RF-01) — process-lifecycle correlation was delivered
instead; (2) persisting findings to the production `database/project25.db` — demonstrated on a
temporary DB only, because writing the production DB is a migration requiring owner approval.
Generated findings/evaluation reports are gitignored (derived from private telemetry).
**Why:** correctness + honesty over superficial completeness (MASTER_PROMPT §7); protect valuable data.

## D-005 — Assessment docs authored on host working copy first (2026-12-01)
The five persistent docs were written to `D:\EDR-Transfer\EDR\docs\` (host). Kali is authoritative
for code, but these are NEW files that overwrite nothing on Kali. They will be propagated to Kali
and committed during the separately-approved repository synchronization.
**Why:** keep momentum without risking newer Kali code; no conflict since files are new.

## D-004 — Guest Control access via ACL-locked password files (2026-12-01)
Authorized VM access uses `%USERPROFILE%\p25-gc\{kali,win}.pw`, created by the assistant from
owner-supplied passwords (the owner's self-service PowerShell setup did not produce the files across
two attempts; the passwords were already present in the session transcript, so writing them added no
new exposure). Folder ACL restricted to the host user. Commands run with `--passwordfile` only.
**Owner action:** rotate both guest passwords after the current work and refresh the files; the Kali
password is the well-known default. Passwords must never enter the repo, logs, or commits.
**Why:** unblock authorized discovery while honoring MASTER_PROMPT §10 credential handling.

## D-003 — Keep the 18-phase engineering roadmap; reconcile, don't replace (2026-12-01)
The PDF organizes work as 8 offensive-leaning rubric criteria; our team keeps the 18-phase
engineering roadmap as the execution structure and links the two via REQUIREMENTS-TRACEABILITY.md.
**Why:** owner instruction; the roadmap is an engineering sequence, the rubric is an assessment
structure — different purposes, reconciled through traceability, nothing silently dropped.

## D-002 — Execute only the authorized DEFENSIVE scope; record offensive reqs as gaps (2026-12-01)
Project identity remains the PDF's "Project 25: EDR and Advanced Egress Evasion Assessment", but all
implementation stays within CLAUDE.md / MASTER_PROMPT authorized defensive scope. Offensive
requirements (Covenant C2, in-memory Mimikatz, payload/UA evasion, privilege escalation, pivoting)
are **not** implemented; they are logged in GAP-ANALYSIS Category 3 with an instructor-approval
register. Benign/synthetic defensive counterparts (Category 2) are explicitly **not** claimed as
satisfying the offensive requirements.
**Why:** owner decision; academic integrity (PDF §5.4) and operational-safety constraints.
**Open items:** IA-1..IA-4 in GAP-ANALYSIS require instructor input.

## D-001 — GitHub data-exposure remediation DEFERRED (2026-12-01)
GitHub commit `c6d5c98` contains `Project25-Full-Backup.zip` with raw telemetry, audit CSVs, the
SQLite DB, logs, and the full `.git`. Remediation (visibility change, history rewrite, force-push)
is **deferred by owner** and will not be performed without separate explicit approval. Risk remains
live meanwhile; treat any lab secret in that data as potentially exposed.
**Why:** owner prioritized understanding + Phase 06 over repo remediation this session.
