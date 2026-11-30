# Project 25 — EDR and Egress Policy Assessment

University cybersecurity research lab. A defensive prototype for endpoint telemetry, local HTTP policy evaluation, rule matching and experimental assessment. Run only on authorized, isolated virtual machines. The current local implementation is not a commercial EDR or a real forwarding proxy.

**Repository:** https://github.com/khaliedsaiedamer2004-cmyk/EDR  
**Baseline:** 30 November 2026; Phase 06.2 verified. Phase 06.3–06.4 code was supplied as instructions but its execution has not yet been verified. Check the actual Git commit and test results before declaring those steps complete.

## Start here

| Document | Purpose |
|---|---|
| [00 — onboarding](docs/handoff/00-ONBOARDING.md) | Prerequisites, clone, choose reproduction mode |
| [01 — lab environment](docs/handoff/01-LAB-ENVIRONMENT.md) | VirtualBox, Windows, Kali, isolation and connectivity |
| [02 — architecture and Phase 03](docs/handoff/02-ARCHITECTURE.md) | Source tree, environment, SQLite |
| [03 — Phase 04](docs/handoff/03-PHASE04-POLICY.md) | HTTP policy simulator, tests and evidence |
| [04 — Phase 05](docs/handoff/04-PHASE05-TELEMETRY.md) | Sysmon, audit policy, collectors, experiments and data transfer |
| [05 — Phase 06](docs/handoff/05-PHASE06-EDR.md) | Verified loader, rule engine checkpoint and next steps |
| [06 — reproduce the baseline](docs/handoff/06-REPRODUCIBILITY.md) | Exact frozen dataset, private artifacts, verification and VM export |
| [07 — progress and limitations](docs/handoff/07-PROJECT-STATUS.md) | Roadmap, acceptance evidence, known gaps |
| [08 — publishing](docs/handoff/08-PUBLISHING.md) | Owner upload via host without opening lab egress |
| [Contributing](CONTRIBUTING.md) | Branches, review, ownership and merge procedure |

## Quick start (Kali, after cloning or restoring the Git bundle)

```bash
cd ~/Project25
python3 -m venv .venv
source .venv/bin/activate
python --version
python -m unittest discover -s tests -p 'test_*.py' -v
```

No third-party Python dependency has been confirmed for the verified baseline. Inspect the committed tree for later changes. Restore the private frozen dataset before running the fixed Phase 05 validator or the Phase 06 dataset analysis. Do not substitute newly collected data and expect the historical counts.

## Important distinction

Git reproduces committed source. A SHA256-verified private archive reproduces the frozen data. A separately preserved, powered-off VM copy reproduces much of the machine disk state, subject to hypervisor, licensing and hardware differences. A clean installation cannot guarantee identical live event IDs, timestamps, MAC addresses, hashes of OS binaries, or system background activity.
