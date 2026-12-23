#!/bin/bash
run_audit() {
    set -euo pipefail
    trap 'exit 70' ERR
    local dir="$HOME/.local/share/agent-audit" url=https://github.com/pastukhov/agent-audit.git
    export GIT_TERMINAL_PROMPT=0
    unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
    local start="$PWD"
    if [[ ! -e "$dir" && ! -L "$dir" ]]; then
        git clone --branch main -- "$url" "$dir" >&2
    else
        cd "$dir"
        local changes
        changes=$(git status --porcelain --untracked-files=all)
        if [[ ! -d .git || $(git branch --show-current) != main || -n "$changes" ]]; then
            echo "Expected a clean main checkout in $dir" >&2
            exit 70
        fi
        git fetch --no-tags "$url" refs/heads/main >&2
        git merge-base --is-ancestor HEAD FETCH_HEAD || {
            echo "Local branch diverged or ahead. Stopping." >&2
            exit 70
        }
        git merge --ff-only FETCH_HEAD >&2
    fi
    "$dir/install.sh" >&2
    cd "$start"
    trap - ERR
    exec /usr/bin/python3 -IS "$dir/analyze.py" "$@"
}
run_audit "$@"
