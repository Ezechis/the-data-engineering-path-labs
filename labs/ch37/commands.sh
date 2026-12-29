#!/usr/bin/env bash
# Chapter 37 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch37 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "37.1 Killed"
run 'bash begin.sh'
run 'python all_at_once.py sample.csv'
run 'python room.py 100 all_at_once.py orders.csv'
run 'head -n 3 orders.csv'

section "37.3 One line at a time"
run 'python slowly.py lane'
run 'python slowly.py chain'
run 'python by_hand.py'
run 'python room.py 25 belt.py orders.csv'
run "sed -n -e 104211p -e 287311p -e 419012p orders.csv"
run 'python again.py'

section "37.4 What has to be remembered"
run 'python room.py 50 repeated.py remember orders.csv'
run 'python room.py 25 repeated.py neighbour orders.csv'

section "37.5 Doors that close by themselves"
run 'python careless.py 2>&1 | tail -n 1'
run 'wc -l < deals.csv'
run 'rm deals.csv'
run 'python deals.py orders.csv deals.csv'
run 'sed "s/if len(odd) > most_odd/if len(odd) > 0/" deals.py > strict.py'
run 'python strict.py orders.csv strict.csv'
run 'ls strict.csv*'

section "37.6 By the lorry-load"
run 'python fill.py each 200'
run 'python fill.py together 2000'
run 'python fill.py loads'
run 'python fill.py file'

section "37.7 A reader that never gets tired"
run 'python worth.py CHIBANK 1000'
run 'python worth.py CHIBNK 1000 2>&1 | tail -n 1'
run 'mypy'
run 'ruff check --output-format concise'
run "python -c \"from worth import write_down; write_down('line 3'); print(write_down('line 9'))\""

section "37.8 Three tools, and two answers"
run 'python with_pandas.py'
run 'python with_polars.py'
run 'duckdb < with_duckdb.sql'
run "sed 's/read_csv(\"deals.csv\")/read_csv(\"deals.csv\", keep_default_na=False)/' with_pandas.py > with_all.py"
run 'python with_all.py'
run 'python matrix.py matrix.csv'
run 'python matrix.py matrix_bola.csv'

section "37.9 Proving it"
run 'python race.py orders.csv'
run 'python exchange.py 2026-01-12 4 four_days.csv'
run 'python room.py 25 belt.py four_days.csv | tail -n 2'
run 'python -m pytest -q'

section "Three questions of your own"
run 'python biggest.py orders.csv'

section "Your own piece"
run 'python yours.py sample/first_try.py'
run 'python yours.py sample/no_repeats.py'

section "Break it on purpose, 1"
run "sed 's/checked(rows(path), odd)/list(checked(rows(path), odd))/' belt.py > piled_up.py"
run 'python piled_up.py sample.csv'
run 'python room.py 25 piled_up.py orders.csv'

section "Break it on purpose, 2"
run 'python save.py'
run 'ls saved.csv'
run "sed 's/^save(\(.*\))\$/for number in save(\1): last = number/' save.py > pulled.py"
run 'python pulled.py'
run 'wc -l < saved.csv'

section "Second reading A. Where does the time go?"
run 'python early.py orders.csv > early.txt; python belt.py orders.csv > late.txt; diff early.txt late.txt && echo "the same answer"'
