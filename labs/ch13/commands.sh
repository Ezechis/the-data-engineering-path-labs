#!/usr/bin/env bash
# Chapter 13 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch13 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again

section "13.1 Twelve orders out of fourteen"
step 1 2 3

section "13.3 A question with three answers"
step 4 5

section "13.4 AND, OR and NOT"
step 6 7 8 9 10

section "13.5 Lists, ranges and patterns"
step 11 12 13 14 15

section "13.6 What does this blank mean?"
step 16 17 18 19

section "13.7 A place for every row"
step 20 21 22

section "13.8 A list with a blank in it"
step 23 24

section "13.9 Proving it"
run 'python3 roll_call.py'
run 'python3 -m pytest -q'

section "Break it on purpose"
broken 1 2 3 4

section "Lab 13, Part B"
answer 1 2 3

section "Second reading A"
step 25 26
