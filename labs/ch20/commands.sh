#!/usr/bin/env bash
# Chapter 20 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch20 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# It takes about a minute. The times are hidden, because they are different on each computer.

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=big.duckdb

plan() { for number in "$@"; do ask questions.sql "Step $number" | python3 hide_times.py; done; }

section "20.1 The page that takes too long"
duckdb "$DATABASE" < big.sql
step 1 2

section "20.3 Ask how it will be done"
plan 3 4

section "20.4 Make an index"
step 5
plan 4 6

section "20.5 What an index costs, and when it is not used"
plan 7 8

section "20.6 The order of the rows"
plan 9
typed questions.sql "Step 10" | python3 hide_times.py

section "20.7 Ask once"
run 'python3 three_ways.py' | sed -E 's/ +[0-9.]+ seconds$/   (time)/'

section "20.8 Two tellers, one account"
run 'python3 two_tellers.py'

section "20.10 Proving it"
run 'python3 -m pytest -q'

section "Break it on purpose"
typed break.sql "Step 1"
run 'python3 two_programs.py'

section "Lab 20, Part B"
typed answers.sql "Question 1" | python3 hide_times.py
typed answers.sql "Question 2"
answer 3
