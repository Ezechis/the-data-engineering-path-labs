#!/usr/bin/env bash
# The foreman of our evenings. Run it from the project's folder, with the project's environment switched on.
#     bash flow/foreman.sh begin       look at the clock, and do what is due. The page is http://localhost:3000
#     bash flow/foreman.sh diary       what is written down?
#     bash flow/foreman.sh test        the tests of flow/. They need the environment of Dagster, and not ours
set -euo pipefail
export DAGSTER_HOME="$PWD/flow/home"
tools=.venv-dagster/bin
[ -d "$tools" ] || tools=.venv-dagster/Scripts
case "${1:-}" in
    begin) exec "$tools/dagster" dev -f flow/evening.py ;;
    diary) # The foreman makes the diary when it begins for the first time. Two who make it at once would be in each other's way.
           [ -e flow/home/history/runs.db ] || { echo "There is no diary yet. Begin the foreman, and wait until it says Serving." >&2; exit 1; }
           exec "$tools/python" flow/diary.py ;;
    test)  exec "$tools/python" -m pytest -q flow ;;
    *)     echo "bash flow/foreman.sh begin, or diary, or test" >&2; exit 2 ;;
esac
