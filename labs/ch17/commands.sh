#!/usr/bin/env bash
# Chapter 17 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch17 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again
duckdb "$DATABASE" < more_tables.sql

section "17.1 Three counts of the same month"
step 1 2 3

section "17.2 The night you leave"
step 4

section "17.3 Days and moments"
step 5 6

section "17.4 Weeks and months"
step 7 8

section "17.5 Whose midnight?"
step 9 10

section "17.6 Text that looks the same"
step 11 12 13

section "17.7 From text to a value"
step 14 15 16
typed questions.sql "Step 17"
step 18

section "17.8 Numbers"
step 19 20

section "17.9 Say it once"
typed questions.sql "Step 21"

section "17.10 Proving it"
run 'python3 -m pytest -q'

section "Break it on purpose"
broken 1 2 3 4

section "Lab 17, Part B"
answer 1 2 3

section "Second reading"
step 22 23
