#!/usr/bin/env bash
# Chapter 18 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch18 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

new_database() {
    begin_again
    duckdb "$DATABASE" < more_tables.sql
}
new_database

section "18.1 Everybody moves to Enugu"
typed questions.sql "Step 1"

note "the database is made again"
new_database
section "18.2 Chalk before the scissors"
typed questions.sql "Step 2"

section "18.3 Look before you cut"
step 3
typed questions.sql "Step 4"

section "18.4 Rows that come, and rows that go"
typed questions.sql "Step 5"
step 6
typed questions.sql "Step 7"

section "18.5 Two changes that belong together"
step 8 9 8

note "the database is made again"
new_database
typed questions.sql "Step 10"
step 8

section "18.6 All, or nothing"
typed questions.sql "Step 11"
run 'python power_cut.py'

section "18.7 The same file twice"
step 12 13 14 15 16 15

section "18.8 A whole day again"
step 17
typed questions.sql "Step 18"
step 17

section "18.9 Proving it"
run 'python -m pytest -q'

section "Break it on purpose"
typed break.sql "Step 1"
broken 2
note "the database is made again"
new_database
typed break.sql "Step 3"
typed break.sql "Step 4"

section "Lab 18, Part B"
note "the database is made again"
new_database
typed answers.sql "Question 1"
typed answers.sql "Question 2"
typed answers.sql "Question 3"

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/orders_again.sql'

section "Second reading"
step 19 19
