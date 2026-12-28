#!/usr/bin/env bash
# Chapter 16 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch16 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again
duckdb "$DATABASE" < published.sql

section "16.1 Two averages for one day"
step 1 2 3

section "16.3 A question inside a question"
step 4 5 6

section "16.4 One step at a time"
step 7 8

section "16.5 Keep the question"
typed questions.sql "Step 9"

section "16.6 A row beside its group"
step 10 11

section "16.7 First, second, third"
step 12 13 14

section "16.8 The same rate twice"
step 15 16 17 18
typed questions.sql "Step 19"
step 20

section "16.9 The rows before this one"
step 21 22 23

section "16.10 How does the day compare?"
step 24

section "16.11 Proving it"
run 'python3 five.py'
run 'python3 -m pytest -q'

section "Break it on purpose"
broken 1 2 3 4

section "Lab 16, Part B"
answer 1 2 3

section "Second reading"
step 25 26
