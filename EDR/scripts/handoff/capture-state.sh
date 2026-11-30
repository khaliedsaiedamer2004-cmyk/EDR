#!/usr/bin/env bash
# Read-only inventory of the project, writing reports to ignored evidence/ only.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
mkdir -p evidence/handoff
out=evidence/handoff
{
  echo '=== UTC capture time ==='; date -u +%FT%TZ
  echo '=== Commit ==='; git rev-parse HEAD
  echo '=== Working tree ==='; git status --short
  echo '=== Recent history ==='; git log --oneline -5
  echo '=== OS ==='; cat /etc/os-release
  echo '=== Python ==='; python --version
  echo '=== SQLite ==='; python -c 'import sqlite3; print(sqlite3.sqlite_version)'
  echo '=== Git ==='; git --version
  echo '=== Network (private lab report) ==='; ip -br a; ip route; ip -6 route
  echo '=== Database ==='
  if [ -f database/project25.db ]; then sqlite3 -readonly database/project25.db 'PRAGMA integrity_check;'; else echo 'No local database'; fi
  echo '=== Resources ==='; free -h; df -h /
} > "$out/environment.txt"
git ls-files -z | xargs -0 -r sha256sum > "$out/tracked-working-tree.sha256"
: > "$out/dataset.sha256"
for f in datasets/windows/telemetry-batch-v1.jsonl datasets/windows/telemetry-incremental-v2.jsonl datasets/windows/telemetry-experiment-v1.jsonl; do
  if [ -f "$f" ]; then sha256sum "$f" >> "$out/dataset.sha256"; else printf 'MISSING %s\n' "$f" >&2; fi
done
printf 'Private manifest saved in %s; review before sharing.\n' "$out"
