#!/usr/bin/env bash
# Chapter 26 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch26 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=lab26.duckdb
rm -rf work

section "26.1 The average was fine"
run 'python3 make_visits.py'
run 'head -n 3 work/visits.csv'
step 1 2

section "26.3 Which wait is the wait?"
step 3 4 5

section "26.4 One page, five questions"
step 6 7

section "26.5 What may be added up"
step 8 9

section "26.6 Nearly full"
run 'python3 how_busy.py'

section "26.7 Something always breaks"
run 'python3 try_again.py'

section "26.9 A promise that can be checked"
step 10 11

section "26.10 Proving it"
run 'python3 how_busy.py 40 42'
run 'python3 -m pytest -q'

section "Lab 26, Part B"
answer 1
run 'python3 how_busy.py 40; python3 how_busy.py 80 --needs 10'

section "Break it on purpose"
broken 1 2
run 'python3 how_busy.py 50 55'

section "Second reading A. How many are waiting?"
run 'python3 waiting.py'

section "Second reading B. When everybody asks again"
run 'python3 everybody_again.py'
