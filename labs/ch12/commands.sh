#!/usr/bin/env bash
# Chapter 12 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch12 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# It works on a copy of this folder, so your own database is not touched.

set -u
cd "$(dirname "$0")" || exit 1
COPY="$(mktemp -d)"
trap 'cd / && rm -rf "$COPY"' EXIT
cp -r data tests break answers ./*.sql ./*.py "$COPY"
cd "$COPY" || exit 1

export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 NO_COLOR=1 COLUMNS=80
export PYTEST_ADDOPTS="-p no:cacheprovider"
# DuckDB prints differently for an AI assistant. This lab prints what a person sees.
export DUCKDB_AGENT_MODE=0
DATABASE=brokerage.duckdb
NARROW=''
# In Git Bash on Windows, the environment's Python is called python, not python3.
if [ -x "${VIRTUAL_ENV:-}/Scripts/python.exe" ]; then
    python3() { python "$@"; }
    export COLUMNS=81
    NARROW='s/ \[100%\]$/[100%]/'
fi

sql() { duckdb "$DATABASE" -c "$1" 2>&1 | tr -d '\r'; }

part() {
    # The SQL of one numbered step of a file, without the line that names it.
    awk -v start="-- $2:" 'index($0, "-- ") == 1 { on = (index($0, start) == 1); next } on' "$1" |
        sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'
}

ask() {
    # Print one step as you would type it at DuckDB's prompt, then what DuckDB answers.
    local words
    words="$(part "$1" "$2")"
    printf '%s\n' "$words"
    sql "$words"
    printf '\n'
}

run() {
    # Print a command as you would type it in the shell, then run it.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | tr -d '\r' | sed -E -e "s#$PWD/##" -e 's/(passed|failed) in [0-9.]+s( \([0-9:]+\))?$/\1/' \
        -e 's/^(FAILED [^ ]+) - .*/\1/' -e '/^(FAILED|tests)/s#\\#/#g' -e "$NARROW"
    printf '\n'
}

step() { for number in "$@"; do ask questions.sql "Step $number"; done; }
refused() { for number in "$@"; do ask refused.sql "Refused $number"; done; }
note() { printf '(%s)\n\n' "$1"; }
section() { printf '==== %s ====\n\n' "$1"; }

section "12.3 Write the rules down"
sql "$(cat clients.sql)"
step 1 2 3

section "12.4 Try to get past it"
refused 1 2 3 4
step 2 4 5 6 24

section "12.5 Rows that point at other rows"
sql "$(cat trades.sql)"
step 7 8
refused 5 6 7

section "12.6 Three things you can do with a table"
step 9 10 11 12 13 14 15 16

section "12.7 Never by the name"
step 17 18

section "12.8 A blank that means something"
step 19 20 21

section "12.9 No order, and sometimes twice"
step 22 23

section "12.10 Proving it"
run 'python3 from_python.py'
run 'python3 -m pytest -q'

section "Break it on purpose"

broken() {
    # Begin a new database in which one rule is missing.
    note "$1"
    DATABASE="$2.duckdb"
    sql "$(cat "break/$2.sql")"
}

broken "Mistake 1. A register without a key" no_key
for number in "Step 1" "Step 2" "Step 3"; do ask break/questions.sql "$number"; done
broken "Mistake 2. Trades that point at nobody" no_reference
for number in "Step 4" "Step 5" "Step 6"; do ask break/questions.sql "$number"; done
broken "Mistake 3. Client numbers as numbers" as_integer
ask break/questions.sql "Step 7"
note "Mistake 4. Put together, and nobody said how"
DATABASE=brokerage.duckdb
ask break/questions.sql "Step 8"

section "Lab 12, Part B"
for number in 1 2; do ask answers/questions.sql "Question $number"; done
note "Write pricebook.sql until the tests pass. This is the answer in the folder answers"
cp answers/pricebook.sql pricebook.sql
run 'python3 -m pytest -q tests/pricebook.py'
