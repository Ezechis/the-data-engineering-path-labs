#!/usr/bin/env bash
# Chapter 31 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch31 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=year.duckdb

ask_star() { for number in "$@"; do ask star.sql "Step $number"; done; }

section "31.1 Eleven right numbers"
begin_again
run 'python materialize.py'
ask_star 1 2

section "31.3 Numbers in the middle, words around them"
ask_star 3 4

section "31.4 A table of days"
ask_star 5 6

section "31.5 A key of our own"
ask_star 7

section "31.6 What may be added up"
ask_star 8

section "31.7 A percentage comes last"
ask_star 9

section "31.8 Two facts, side by side"
ask_star 10 11

section "31.9 Make it, look at it, change places"
run 'cp star/dim_branch.sql before.sql'
run "sed -i '/UNION ALL/,\$d' star/dim_branch.sql"
run 'python materialize.py'
run "duckdb year.duckdb -c 'SELECT count(*) AS branches FROM dim_branch'"
run 'mv before.sql star/dim_branch.sql'
run 'python materialize.py'

section "31.10 Proving it"
run 'python -m pytest -q'

section "Lab 31, worked answers"
answer 2

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/client_months.sql'

section "Break it on purpose"
run "sed -i 's/LEFT JOIN trade_branch/JOIN trade_branch/' star/fact_trades.sql"
run 'python materialize.py'
run "sed -i 's/^JOIN trade_branch/LEFT JOIN trade_branch/' star/fact_trades.sql"

section "Second reading A. A row that fills up, and a row without a number"
run 'python materialize.py more/fact_steps.sql more/fact_visits.sql'
for number in 1 2 3; do ask second.sql "Step $number"; done

section "Second reading B. One table in two roles"
ask second.sql "Step 4"
