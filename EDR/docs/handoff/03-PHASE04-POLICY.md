# 03 — Phase 04: local HTTP policy assessment

## Scope

The original implemented component is a local HTTP service and policy simulator, not a forced-egress gateway or real forward proxy. It does not relay requests to external destinations or inspect encrypted HTTPS. A course-specified gateway/inspection architecture requires separate work and instructor approval of any substitution.

## Components

- `config/proxy_config.json`: listen IP/port, authorized client, log/database paths.
- `config/egress_policy.json`: default-deny policy, GET/HEAD, required User-Agent, simulated allowed destination ports 80/443.
- `proxy/proxy_service.py`: local service on 10.10.250.5:8080, `/lab-test`.
- `proxy/policy_engine.py`: evaluates policy conditions.
- `proxy/event_logger.py`: JSONL decision log at `logs/proxy.log`.
- `proxy/database_writer.py`: batch import to SQLite `network_events`.

## Run

Kali Terminal 1:

```bash
cd ~/Project25
source .venv/bin/activate
python proxy/proxy_service.py
```

Leave Terminal 1 running. Kali Terminal 2: `ss -lntp | grep ':8080'`. Windows guest PowerShell:

```powershell
curl.exe --max-time 10 http://10.10.250.5:8080/lab-test
curl.exe --max-time 10 -X POST http://10.10.250.5:8080/lab-test
curl.exe --max-time 10 -I http://10.10.250.5:8080/lab-test
curl.exe --max-time 10 http://10.10.250.5:8080/invalid-test
```

Expected local decisions: ALLOW, DENY, ALLOW, DENY. An HTTP denial does not demonstrate system-wide egress enforcement. Review the actual response and logs rather than assuming status codes for denied requests.

Kali Terminal 2:

```bash
cd ~/Project25
source .venv/bin/activate
tail -n 4 logs/proxy.log
python -m unittest discover -s tests -p 'test_policy_engine.py' -v
python -m unittest discover -s tests -p 'test_event_logger.py' -v
```

Inspect the importer entry point and its CLI in the committed `proxy/database_writer.py` before invoking it; the exact original invocation was not captured in this handoff. Use `python proxy/database_writer.py` only if the source confirms that entry point. Inspect resulting data using:

```bash
sqlite3 database/project25.db 'SELECT decision, COUNT(*) FROM network_events GROUP BY decision;'
sqlite3 database/project25.db 'PRAGMA integrity_check;'
```

Historical baseline: 4 imported rows, 2 ALLOW and 2 DENY; a repeat import inserted 0 and skipped 4. The first 9 unit tests passed. Fresh reruns or later HTTP checks may add rows. The stored destination is the actual local service IP/8080; the policy simulated port 80. User-Agent was required by policy but not captured in the historical database (NULL). Do not report historical totals as new results.

Keep output and evidence locally under `evidence/phase04` (ignored). Record actual commands and results. No external destinations or attack traffic are needed for these local tests.
