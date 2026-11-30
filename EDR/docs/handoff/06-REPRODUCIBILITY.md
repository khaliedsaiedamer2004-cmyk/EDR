# 06 — Reproduce the exact frozen baseline and preserve private artifacts

## Three distinct reproducibility targets

1. **Source identity:** same Git commit SHA, no uncommitted modifications, same tracked files.
2. **Experimental identity:** same original dataset bytes and configuration/report snapshots, validated by SHA256.
3. **VM state identity:** original powered-off VM disk/configuration copy, subject to licensing, private credential review, snapshot-chain integrity and hypervisor differences. Fresh installation cannot reproduce historical records or machine IDs exactly.

## Owner: private data inventory

These paths are intentionally not part of a normal Git clone. Inspect and approve their contents before sharing through restricted team storage. Raw files can contain host/user names, commands, registry data and other identifiers. Never publish tokens/passwords. Do not share data beyond authorized participants. The owner should preserve untouched originals and use separate sanitized versions for publication.

| Path | Purpose |
|---|---|
| `datasets/windows/telemetry-batch-v1.jsonl` | 200 original events |
| `datasets/windows/telemetry-incremental-v2.jsonl` | 218 original events |
| `datasets/windows/telemetry-experiment-v1.jsonl` | 342 original events |
| `datasets/windows/ground-truth.csv`, `.json` | 8 original benign tests |
| `config/windows/audit-policy-baseline.csv`, `audit-policy-configured.csv` | original audit snapshots |
| `config/windows/sysmon-baseline.txt`, `sysmon-configured.txt`, `sysmon-schema.txt` | original sensor evidence |
| `reports/phase05/` | validation, timestamp, attribution, checkpoint and distribution CSV/JSON |
| `evidence/phase05/`, `evidence/phase06/` | private testing evidence; omit temporary recovery/editor files |
| `imports/phase05/` | original private package (optional, redundant) |
| `logs/proxy.log`, `database/project25.db` | optional historical Phase 04 state; database must be copied consistently |

Known frozen hashes:

- Batch: `dc383c4a0406ebad095b5b9f48601e3db52e6b1b9f0c9ba5f74bc20747ec525e`
- Experiment: `2a1bdf0099a2bdb280d139548e26312c04169804ecacbb7ed92f0c38bb333648`
- Incremental: compute from the actual original; historical hash not available in this guide.

Owner, on Kali: build a manifest for the actual current state (script included):

```bash
cd ~/Project25
source .venv/bin/activate
bash scripts/handoff/capture-state.sh
```

Review `evidence/handoff/` before sharing. To archive the approved minimum historical input and reports, without raw recovery files, credentials or VM images:

```bash
mkdir -p ~/EDR-Transfer
cd ~/Project25
tar -czf ~/EDR-Transfer/EDR-private-data.tar.gz datasets/windows reports/phase05 config/windows/audit-policy-configured.csv config/windows/audit-policy-baseline.csv config/windows/sysmon-baseline.txt config/windows/sysmon-configured.txt config/windows/sysmon-schema.txt
cd ~/EDR-Transfer
sha256sum EDR-private-data.tar.gz > EDR-private-data.tar.gz.sha256
```

Run only after confirming all listed files exist and reviewing contents. Do not publish this archive on GitHub. Transfer over approved access-controlled storage. Add additional reviewed evidence separately; do not include the editor recovery folder. For a consistent SQLite copy, stop writers or use the SQLite `.backup` command into a separate reviewed private path; do not copy an active database with possible WAL sidecars blindly.

## Collaborator: restore privately and verify

Place the archive and checksum in a private local folder. Verify:

```bash
sha256sum -c EDR-private-data.tar.gz.sha256
tar -tzf EDR-private-data.tar.gz
```

Inspect entries before extraction, use only the trusted owner-provided archive. Extract into a staging directory first; do not overwrite your own experimental files. For a clean clone only:

```bash
mkdir -p ~/EDR-private-staging
tar -xzf EDR-private-data.tar.gz -C ~/EDR-private-staging
```

Copy the approved relative paths from staging into `~/Project25` after checking for collisions. On a clean clone, the following copies do not replace tracked source because the archive contains only the listed private paths:

```bash
cp -an ~/EDR-private-staging/datasets ~/Project25/
cp -an ~/EDR-private-staging/reports ~/Project25/
cp -an ~/EDR-private-staging/config/windows/*.csv ~/Project25/config/windows/
cp -an ~/EDR-private-staging/config/windows/*.txt ~/Project25/config/windows/
cd ~/Project25
sha256sum datasets/windows/telemetry-experiment-v1.jsonl
python tests/validate_windows_dataset.py
python -m edr.core.event_loader datasets/windows/telemetry-experiment-v1.jsonl
```

If an existing file differs, stop and compare hashes; do not silently overwrite. Record the dataset hash and test count. Do not copy the old state checkpoint to a different live Windows log stream.

## Exact machine handoff (optional and private)

The owner should shut down both guests cleanly, verify no saved-state operations/writers, record VirtualBox version and `VBoxManage showvminfo <actual-name> --machinereadable` on the host, and record original disk/ISO hashes, network name, adapters, memory, CPU, guest versions and snapshot state. Review those reports privately because they can expose host paths and identifiers.

For the closest disk-state copy, preserve the complete powered-off VM directory and any external disk or snapshot dependencies, using the VirtualBox supported clone/backup process. Keep a separate owner backup. VirtualBox OVA export/import can simplify portability but may not preserve snapshot history, machine identifiers or every hardware setting. Do not promise bit-identical runtime behavior. Share only licensed images and approved data, with lab-only credentials reviewed or rotated. Never upload disk images to GitHub. Use separate isolated internal networks per team member; duplicate IP/MAC/hostnames must not coexist on one shared network. Verify VM settings and dataset hashes after import.

## Acceptance checklist

- Same approved Git SHA; clean tree.
- Same frozen dataset SHA256 and 342/19/0/0 fixed validation result.
- 21 historical baseline tests pass (or documented additional tests on a later commit).
- Correct internal subnet, no external default route, temporary shares removed.
- If reproducing machine state: compare actual host/guest manifests and record differences.
- New experiment records are labeled separately, never presented as the frozen original.
