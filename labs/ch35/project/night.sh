#!/usr/bin/env bash
# One night's work, after the office was asked: bash night.sh 2027-01-12
# It is told which evening it is for, and it may run again, as often as you like.
# It works on a copy. The old database answers questions until the copy is right.
set -euo pipefail
evening="${1:?for which evening? bash night.sh 2027-01-12}"
book=docs/runs.csv

python src/land.py check
[ ! -e work/markets.duckdb.wal ] || { echo "work/markets.duckdb is open somewhere. Close it first" >&2; exit 1; }
rm -f work/new.duckdb work/new.duckdb.wal
cp work/markets.duckdb work/new.duckdb

python src/night.py "$evening" --in work/new.duckdb
python src/check_answers.py --in work/new.duckdb > work/checked.txt || { cat work/checked.txt >&2; exit 1; }
python src/safely.py work/new.duckdb work/markets.duckdb

# First the work, and then its line. If the light goes between the two, the next run does no harm.
[ -f "$book" ] || echo "evening,done_at_utc,answers,new,changed,gone,days_made_again,trades,naira" > "$book"
cat work/this_run.csv >> "$book"
