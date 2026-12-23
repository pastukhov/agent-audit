#!/bin/bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")" && pwd -P)
bin="$HOME/.local/bin"
mkdir -p -- "$bin"
for name in codex-clean skill-audit; do
    src="$root/$name"
    if [[ $name == skill-audit ]]; then src+=.py; fi
    [[ -x "$src" ]] || { echo "Missing executable: $src" >&2; exit 1; }
    dst="$bin/$name"
    if [[ -e "$dst" || -L "$dst" ]]; then
        [[ -L "$dst" && "$dst" -ef "$src" ]] || { echo "Conflict: $dst" >&2; exit 1; }
    fi
done
[[ -L "$bin/codex-clean" ]] || ln -sT -- "$root/codex-clean" "$bin/codex-clean"
[[ -L "$bin/skill-audit" ]] || ln -sT -- "$root/skill-audit.py" "$bin/skill-audit"
echo "Installed in $bin"
