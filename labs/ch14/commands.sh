#!/usr/bin/env bash
# Chapter 14 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch14 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again
duckdb "$DATABASE" < exchange.sql

section "14.1 Twenty-five lines for twenty-four trades"
step 1 2 3 4

section "14.3 How many lines will there be?"
step 5 6

section "14.4 Keep everybody"
step 7 8

section "14.5 Who is not there?"
step 9 10 11 12 13 14

section "14.6 ON or WHERE?"
step 15 16

section "14.7 A trade and its rate"
step 17 18 19 20 21

section "14.8 One under the other"
step 22 23 24

section "14.9 Proving it"
run 'python check_join.py'
run 'python -m pytest -q'

section "Break it on purpose"
broken 1 2 3 4 5

section "Lab 14, Part B"
answer 1 2 3

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/who_bought_what.sql'

section "Second reading"
step 25 26
