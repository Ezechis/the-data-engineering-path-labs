#!/usr/bin/env bash
# Chapter 19 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch19 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=firm.duckdb
duckdb "$DATABASE" < sheet.sql

section "19.1 Three troubles"
step 1 2
typed questions.sql "Step 3"
typed questions.sql "Step 4"

section "19.3 What is this a fact about?"
step 5 6

section "19.4 One value in each box"
step 7 8

section "19.6 What you can count, and what you cannot"
step 9

section "19.7 The five tables"
cat design.sql fill.sql | duckdb "$DATABASE"
typed questions.sql "Step 10"
typed questions.sql "Step 11"
typed questions.sql "Step 12"

section "19.8 The table in the middle"
typed questions.sql "Step 13"

section "19.9 Rules that keep it so"
typed questions.sql "Step 14"

section "19.10 Proving it"
note "the database is made again"
rm "$DATABASE"
cat sheet.sql design.sql fill.sql | duckdb "$DATABASE"
step 15
run 'python3 -m pytest -q'

section "Break it on purpose"
typed break.sql "Step 1"
typed break.sql "Step 2"
broken 3

section "Lab 19, Part B"
answer 1
typed answers.sql "Question 2"
typed answers.sql "Question 3"

section "Second reading"
typed questions.sql "Step 16"
