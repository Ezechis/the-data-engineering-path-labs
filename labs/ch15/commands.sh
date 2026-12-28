#!/usr/bin/env bash
# Chapter 15 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch15 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again

section "15.1 Two averages"
step 1 2 3

section "15.3 One line for a whole table"
step 4 5 6 7

section "15.4 One line for each group"
step 8 9 10

section "15.5 Before the groups, and after"
step 11 12 13

section "15.6 Do not average the averages"
step 14 15

section "15.7 What were the day's trades worth in dollars?"
step 16 17 18

section "15.8 A group with nobody in it"
step 19 20 21

section "15.9 Proving it"
run 'python3 parts.py'
step 22 23
run 'python3 every_trade.py'
run 'python3 -m pytest -q'

section "Break it on purpose"
broken 1 2 3

section "Lab 15, Part B"
answer 1 2 3

section "Second reading"
step 24 25
