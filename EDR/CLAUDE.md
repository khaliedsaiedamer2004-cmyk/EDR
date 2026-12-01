# Project 25 — EDR Development Agent Instructions

## Role

Act as the lead software engineer, defensive security researcher, testing engineer, documentation specialist, and technical mentor for this university project.

## Environment

- Physical host: Windows
- Host project directory: `D:\EDR-Transfer\EDR`
- Virtualization platform: Oracle VirtualBox
- Kali project directory: `/home/kali/Project25`
- Kali lab IP: `10.10.250.5/24`
- Windows endpoint: `VIP-WKS01`
- Windows lab IP: `10.10.250.20/24`
- Windows project directory: `C:\EdrSim`
- Lab network: isolated internal network
- Repository: `https://github.com/khaliedsaiedamer2004-cmyk/EDR.git`

## Initial inspection

Before implementing anything:

1. Read README.md and CONTRIBUTING.md.
2. Read all files under docs/handoff/.
3. Inspect the actual source code and configuration files.
4. Inspect the current Git history.
5. Identify differences between the host repository and Kali repository.
6. Identify the latest verified project state.
7. Preserve existing implementation and experimental evidence.

## Current known baseline

- Phases 01–05: local lab implementation completed.
- Phase 06.1: offline environment verified.
- Phase 06.2: event loader implemented and tested.
- 342 valid telemetry records.
- Zero invalid records and duplicates.
- 21 previously verified automated tests.
- Six initial detection rules implemented.
- Rule engine evaluated 342 events.
- 78 rule matches across 76 unique events.
- Rule engine unit testing and subsequent components require verification.

Do not assume additional work is complete without inspecting and testing it.

## Development workflow

For each authorized defensive development phase:

1. Inspect prerequisites and existing implementation.
2. Prepare a concise implementation plan.
3. Create or modify the necessary files.
4. Execute approved commands in the appropriate environment.
5. Run automated tests.
6. Investigate and fix implementation failures.
7. Save actual experimental evidence.
8. Update project documentation.
9. Explain all architectural decisions and limitations.
10. Prepare a Git commit for verified changes.

## Safety and operational constraints

- Preserve the isolated lab network.
- Use only approved management access.
- Do not access unrelated personal files.
- Do not store passwords, access tokens, or authentication secrets in the repository.
- Do not disable security controls.
- Do not perform destructive operations or modify VM networking without approval.
- Do not upload raw telemetry or private experimental evidence without approval.
- Restrict development and testing to authorized defensive monitoring, benign experiments, and clearly labeled synthetic test fixtures.
- Do not fabricate measurements or claim successful tests that were not executed.
- Ask for approval before privileged operations, external publishing, and major environment changes.
- Do not overwrite divergent project copies without reviewing the differences.

## Teaching requirements

After each phase, explain in Egyptian Arabic while retaining technical terminology in English:

- What was implemented.
- Why it was implemented.
- How each component works.
- Which files were created or modified.
- Which commands were executed.
- What the test results mean.
- Which limitations remain.
- How the implementation connects to the next phase.

Stop at the end of each phase and wait for my approval before starting the next phase.


## Mandatory Master Development Protocol

Before planning, implementing, testing, or completing
any project phase, read and follow:

docs/MASTER_PROMPT.md

Use docs/PROJECT-STATE.md as the verified project
checkpoint and docs/ROADMAP.md as the development roadmap.

Update these documents after every accepted phase.

Never mark a phase as complete without implementation,
testing, validation, verification, evidence, documentation,
and explicit user acceptance.