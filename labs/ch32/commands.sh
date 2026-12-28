#!/usr/bin/env bash
# Chapter 32 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch32 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=year.duckdb

ask_time() { for number in "$@"; do ask time.sql "Step $number"; done; }

section "32.1 January has changed"
begin_again
ask_time 1 2

section "32.5 One history out of four lists"
run 'python history.py --lists-only'

section "32.6 Which line for which trade?"
run 'python materialize.py'
ask_time 3 4 5

section "32.7 The list is not the day"
ask_time 6 7
run 'cat data/slips.csv'
run 'python history.py'
run 'python materialize.py'
ask_time 6 7

section "32.8 As it was, and as it is"
ask_time 8

section "32.10 Proving it"
run 'python -m pytest -q'

section "Lab 32, worked answers"
answer 2 3

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/clients_on.sql'

section "Break it on purpose"
run 'cp star/fact_trades.sql before.sql'
run "sed -i '/AND t.trade_date >= c.valid_from/d' star/fact_trades.sql"
run 'python materialize.py'
run 'cp before.sql star/fact_trades.sql'
run "sed -i 's/t.trade_date < c.valid_until/t.trade_date <= c.valid_until/' star/fact_trades.sql"
run 'python materialize.py'
run 'mv before.sql star/fact_trades.sql'
run "sed -i 's/\"name\": \"write over\"/\"name\": \"new line\"/' history.py"
run 'python history.py | tail -n 1'
run 'python materialize.py | tail -n 2'
broken 1
run "sed -i 's/\"name\": \"new line\"/\"name\": \"write over\"/' history.py"
run 'python history.py | tail -n 1'
run 'python materialize.py | tail -n 1'

section "Second reading A. What was true, and what was known"
ask second.sql "Step 1"

section "Second reading B. One step back"
ask second.sql "Step 2"
