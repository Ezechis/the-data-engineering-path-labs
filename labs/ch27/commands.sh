#!/usr/bin/env bash
# Chapter 27 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch27 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
rm -rf work

section "27.1 Half of the clients"
run 'python3 changes.py'
run 'python3 whole_file.py'
run 'python3 whole_file.py --beside'

section "27.3 Write at the end"
run 'python3 try_book.py'

section "27.4 A line that is only half there"
run 'python3 cut.py --no-check'
run 'python3 cut.py'

section "27.5 Three stations"
run 'python3 stations.py'
run 'python3 power.py'

section "27.6 Tidy up"
run 'python3 tidy.py'

section "27.7 Books in order"
run 'python3 sorted_books.py'

section "27.8 In its place, with a diary"
run 'python3 pages.py'
run 'python3 duck_diary.py'

section "27.9 What each of them costs"
run 'python3 compare.py'

section "27.10 Proving it"
run 'python3 -m pytest -q'

section "Lab 27, Part B"
run 'python3 history.py 0001329'

section "Break it on purpose"
run 'python3 break_it.py'

section "Second reading A. Certainly not here"
run 'python3 bloom.py'

section "Second reading B. One trip for many"
run 'python3 commits.py'
