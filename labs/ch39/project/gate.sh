#!/usr/bin/env bash
# The gate of the shared copy. Git runs it before it lets a push in, and what it says is shown to whoever is pushing.
# This is a copy to read, and to begin again with. The one that works stands in the shared copy, in hooks/pre-receive,
# beside its own check.sh. If you change it, send something through that it has to refuse.
set -euo pipefail
while read -r old new branch; do
    if [ "$branch" = refs/heads/main ]; then
        bash "$(dirname "$0")/check.sh" "$new" || { echo "This does not get into main."; exit 1; }
    fi
done
