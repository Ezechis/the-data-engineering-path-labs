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
run 'python changes.py'
run 'python whole_file.py'
run 'python whole_file.py --beside'

section "27.3 Write at the end"
run 'python try_book.py'

section "27.4 A line that is only half there"
run 'python cut.py --no-check'
run 'python cut.py'

section "27.5 Three stations"
run 'python stations.py'
run 'python power.py'

section "27.6 Tidy up"
run 'python tidy.py'

section "27.7 Books in order"
run 'python sorted_books.py'

section "27.8 In its place, with a diary"
run 'python pages.py'
run 'python duck_diary.py'

section "27.9 What each of them costs"
run 'python compare.py'

section "27.10 Proving it"
run 'python -m pytest -q'

section "Lab 27, Part B"
run 'python history.py 0001329'

section "Break it on purpose"
run 'python break_it.py'

section "Second reading A. Certainly not here"
run 'python bloom.py'

section "Second reading B. One trip for many"
run 'python commits.py'
