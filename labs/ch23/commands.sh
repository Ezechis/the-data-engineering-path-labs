#!/usr/bin/env bash
# Chapter 23 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch23 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=companies.duckdb

section "23.1 The dividend that tripled"
run 'python3 flatten.py'

section "23.3 Which fields are there, really?"
step 1 2
run 'python3 paths.py data/disclosures.json'
step 3

section "23.4 Reaching into a document"
step 4 5 6

section "23.5 One table for each list"
step 7 8
begin_again
step 9

section "23.6 A sheet made for people"
run 'cat data/prices_sheet.csv'
run 'python3 read_sheet.py data/prices_sheet.csv > prices.csv'
run 'head -n 8 prices.csv'
step 10
run 'python3 read_sheet.py data/prices_sheet_april.csv'

section "23.7 Headings that are really values"
step 11 12
typed questions.sql "Step 13"
step 14 15

section "23.8 Facts out of a report"
run 'head -n 13 data/annual_report.txt'
run 'python3 check_facts.py'

section "23.9 Proving it"
run 'python3 round_trip.py'
run 'python3 -m pytest -q'

section "Break it on purpose"
broken 1 2 3 4
typed break.sql "Step 5"

section "Lab 23, Part B"
answer 1 2 3

section "Second reading A. Who controls this company?"
step 16 17 18
typed questions.sql "Step 19"
