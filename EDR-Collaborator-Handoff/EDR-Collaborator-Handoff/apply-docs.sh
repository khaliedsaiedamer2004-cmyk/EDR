#!/usr/bin/env bash
# Install documentation only. Never overwrite a different existing file.
set -euo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/payload"
target="${1:-$HOME/Project25}"
cd "$target"
[ "$(git rev-parse --show-toplevel)" = "$(pwd -P)" ] || { echo "Run against the repository root" >&2; exit 1; }
[ -d "$src" ] || { echo 'Missing payload directory' >&2; exit 1; }
conflict=0
while IFS= read -r -d '' file; do
    rel="${file#"$src/"}"
    if [ -e "$rel" ] && ! cmp -s "$file" "$rel"; then
        printf 'CONFLICT: %s (existing file preserved)\n' "$rel" >&2
        conflict=1
    fi
done < <(find "$src" -type f -print0)
[ "$conflict" -eq 0 ] || { echo 'No files installed. Review conflicts before retrying.' >&2; exit 2; }
while IFS= read -r -d '' file; do
    rel="${file#"$src/"}"
    mkdir -p "$(dirname "$rel")"
    if [ ! -e "$rel" ]; then cp -p "$file" "$rel"; fi
    printf 'READY: %s\n' "$rel"
done < <(find "$src" -type f -print0)
echo 'Documentation ready. Review git status and commit explicitly.'
