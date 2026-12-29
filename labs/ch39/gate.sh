#!/usr/bin/env bash
# The gate of the shared copy. Git runs it before it lets a push in, and what it says is shown to whoever is pushing.
# It stands in shared.git/hooks/pre-receive, beside its own check.sh.
set -euo pipefail
while read -r old new branch; do
    if [ "$branch" = refs/heads/main ]; then
        bash "$(dirname "$0")/check.sh" "$new" || { echo "This does not get into main."; exit 1; }
    fi
done
