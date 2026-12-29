#!/usr/bin/env bash
# Everything that is asked of every change of this project, on a clean copy.
#     bash check.sh             the last commit
#     bash check.sh COMMIT      another one
# A clean copy has what was committed, and nothing else that happens to lie about on this computer.
# The project's environment has to be on. The foreman's own one is looked for beside it.
set -euo pipefail
beside="$(dirname "${VIRTUAL_ENV:?switch the environment of the project on first}")"
if command -v cygpath > /dev/null; then beside="$(cygpath -u "$beside")"; fi      # Git Bash on Windows
foreman="$beside/.venv-dagster/bin/python"
[ -e "$foreman" ] || foreman="$beside/.venv-dagster/Scripts/python"
clean="$(mktemp -d)"
trap 'cd / && rm -rf "$clean"' EXIT
git archive "${1:-HEAD}" | tar -x -C "$clean"
unset "${!GIT_@}"                       # from here on, nothing may look back into the repository
cd "$clean"

ask() {
    # Ask one question. If the answer is no, show the first lines that say why, and stop here.
    local question="$1"; shift
    if "$@" > answer.txt 2>&1; then
        echo "yes   $question"
    else
        echo "NO    $question"
        # Only lines that name a file and a line, without the long name of the empty folder, and each of them once.
        sed -e 's#\\\\*#/#g' -e "s#[^ ']*/tmp\.[A-Za-z0-9]*/##g" answer.txt | { grep -E '^[a-z_/]+\.py:[0-9]+:' || tail -n 3; } |
            awk '!seen[$0]++' | head -n 5 | sed 's/^/      /'
        exit 1
    fi
}

# The quick ones first. Whoever has forgotten a bracket hears of it after a second.
ask "Is it free of known traps?             (Ruff)" ruff check --no-cache --output-format concise
ask "Do the pieces fit together?            (mypy)" mypy --cache-dir /dev/null
ask "Would the evening begin as planned?    (the tests in flow/)" "$foreman" -m pytest -q --tb=line -p no:cacheprovider flow
ask "Are the answers right?                 (the tests in tests/)" python -m pytest -q --tb=line -p no:cacheprovider
