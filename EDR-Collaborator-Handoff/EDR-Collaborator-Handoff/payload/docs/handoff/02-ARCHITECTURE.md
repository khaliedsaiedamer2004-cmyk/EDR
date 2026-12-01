# 02 — Phase 03: service architecture and storage

## Data flow

```mermaid
flowchart TD
    W[Windows VIP-WKS01] -->|Local HTTP only| P[Kali policy service :8080]
    P --> L[JSONL policy log]
    L --> N[SQLite network_events]
    W --> S[Sysmon and Windows Security]
    S --> C[PowerShell parser and normalizer]
    C --> D[Versioned JSONL dataset]
    D --> V[Python Event Loader]
    V --> R[Rule engine - next verified milestone]
    R --> A[Future findings and correlation]
    A --> B[SQLite security_events and alerts - pending integration]
```

The two pathways are distinct; Phase 04 policy logs are not automatically Windows endpoint events. Local service listens on port 8080, but policy port 80 is a simulated destination, not external forwarding.

## Repository structure (verified or planned as marked)

```
Project25/
  proxy/                  # verified local HTTP policy components
  config/                 # proxy and egress JSON; Windows Sysmon XML
  collectors/windows/     # PowerShell parser, normalizer, batch/incremental
  database/schema.sql     # SQLite schema
  edr/core/               # verified event_loader.py
  edr/rules/              # package; rule_engine.py only when implemented
  edr/correlation/        # package; future implementation
  edr/storage/            # package; future implementation
  edr/evaluation/         # package; future implementation
  tests/                  # verified regression and dataset tests
  docs/phase05/           # original documentation
  docs/handoff/           # collaborator guides
  datasets/windows/       # private frozen data; ignored by Git
  reports/phase05/        # private historical results
  evidence/               # private execution evidence
  logs/                   # private logs
  imports/                # private transfer packages
  .venv/                  # regenerate; never commit
```

## Kali environment

```bash
cd ~/Project25
python3 -m venv .venv
source .venv/bin/activate
python --version
python -c 'import json,sqlite3,pathlib,datetime,hashlib,logging,collections,unittest; print(sqlite3.sqlite_version)'
```

Original project uses Python standard-library modules for verified components. If a new branch adds dependencies, document and pin them. Reuse the existing `.venv` if present.

## SQLite initialization (fresh clone only)

The original database is ignored and must not be blindly replaced. If a private snapshot has been restored, validate it instead. For a new local database:

```bash
mkdir -p database logs
if [ ! -e database/project25.db ]; then
    sqlite3 database/project25.db < database/schema.sql
fi
sqlite3 database/project25.db '.tables'
sqlite3 database/project25.db 'PRAGMA integrity_check;'
```

Expected tables: `security_events`, `alerts`, `network_events`, `test_results`. Expected integrity output: `ok`. Inspect `.schema` for canonical column definitions. `alerts.event_id` references `security_events.id`, not the Windows Event ID. Enable foreign-key enforcement per database connection when implementing writes. The existing Phase 04 import is batch-based; Phase 06 event/alert persistence is still pending.

## Baseline validation

Run `python -m unittest discover -s tests -p 'test_*.py' -v`. Original Phase 04: 9 tests; after Phase 06.2: 21 tests. Save output to ignored evidence files and record the commit SHA.
