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
run 'python by_hand.py'
run 'python in_sql.py'

section "21.3 Running SQL from Python"
run 'python first_steps.py'

section "21.4 Never build a question out of somebody's text"
run 'python search.py'

section "21.5 What arrives in Python"
run 'python values.py'

section "21.6 Who does what"
run 'python carried.py' | sed -E 's/ +[0-9.]+ seconds$/   (time)/'

section "21.7 A query can be tested"
run 'python -m pytest -q'

section "21.8 Ten tasks, both ways"
run 'python ten_tasks.py'

section "Break it on purpose"
run 'python break_it.py'

section "Lab 21, Part B"
run 'python answers/by_hand_repaired.py'
run 'python answers/find_clients.py'

section "Second reading B. A long answer in pieces"
run 'python in_pieces.py'
