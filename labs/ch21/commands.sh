#!/usr/bin/env bash
# Chapter 21 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch21 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again

section "21.1 One report, and two totals"
run 'python3 by_hand.py'
run 'python3 in_sql.py'

section "21.3 Running SQL from Python"
run 'python3 first_steps.py'

section "21.4 Never build a question out of somebody's text"
run 'python3 search.py'

section "21.5 What arrives in Python"
run 'python3 values.py'

section "21.6 Who does what"
run 'python3 carried.py' | sed -E 's/ +[0-9.]+ seconds$/   (time)/'

section "21.7 A query can be tested"
run 'python3 -m pytest -q'

section "21.8 Ten tasks, both ways"
run 'python3 ten_tasks.py'

section "Break it on purpose"
run 'python3 break_it.py'

section "Lab 21, Part B"
run 'python3 answers/by_hand_repaired.py'
run 'python3 answers/find_clients.py'

section "Second reading B. A long answer in pieces"
run 'python3 in_pieces.py'
