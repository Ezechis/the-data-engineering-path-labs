#!/usr/bin/env bash
# Chapter 24 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch24 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=prices.duckdb

section "24.1 The market hardly moved"
step 1 2

section "24.3 Which code book?"
run 'python books.py'
run 'python which_bytes.py'
run 'duckdb -c "FROM '"'"'data/partners_old.csv'"'"'" 2>&1 | head -n 3'
run 'iconv -f WINDOWS-1252 -t UTF-8 data/partners_old.csv > partners.csv'
run 'duckdb -c "FROM '"'"'partners.csv'"'"'"'

section "24.4 One name, two strings"
step 3 4 5

section "24.5 How people write amounts"
run 'python amounts.py'
run 'python dashes.py'

section "24.6 A box that is too small"
step 6 7

section "24.7 One day, written five ways"
step 8

section "24.8 The hour that London has twice"
step 9
run 'python moments.py'

section "24.9 Three dates for one fact"
typed questions.sql "Step 10"
step 11

section "24.10 Accept it, or say why not"
run 'cat data/price_list_2026-03-13.csv'
run 'python read_prices.py read data/price_list_2026-03-13.csv'
run 'head -n 4 read/prices.csv'
run 'python read_prices.py read data/price_list_2026-03-16.csv data/price_list_2026-03-17.csv'

section "24.11 Does today look like yesterday?"
begin_again
step 12 13 14
run 'python -m pytest -q'

section "Break it on purpose"
run "python -c \"print(open('data/partners_old.csv', encoding='utf-8', errors='ignore').read())\""
run "python -c \"from amounts import read_amount; print(read_amount('1,234', ','))\""
typed break.sql "Step 1"
broken 2

section "Lab 24, Part B"
answer 1 2 3

section "Second reading A. How long is a name?"
step 15

section "Second reading B. A text that was read with the wrong book"
run 'python repair.py'
