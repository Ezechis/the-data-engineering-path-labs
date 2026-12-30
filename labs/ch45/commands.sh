#!/usr/bin/env bash
# Every command of Lab 45, in the order of the chapter. It works on a copy of this folder.
#
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "45.1 The page that cost more than the person who made it"
run 'bash begin.sh'
run 'head -n 4 in/april.csv'
run 'duckdb < sample/who_asked.sql'
run 'duckdb < sample/by_day.sql'
run 'duckdb < sample/the_wall.sql'

section "45.3 The same month, priced three times"
run 'python three_ways.py'
run 'python three_ways.py --sleep 600'
run 'duckdb < sample/turning.sql'

section "45.4 What does one evening cost?"
run 'cat in/bill.csv'
run 'duckdb < sample/one_evening.sql'
run 'sed "s/naira = 1390/naira = 1900/" sample/one_evening.sql | duckdb'

section "45.5 The meter jumps"
run 'python jump.py in/march.csv'
run 'duckdb < sample/hours.sql'
run 'python jump.py in/april_hours.csv'

section "45.6 Do it yourself, or have it done?"
run 'duckdb < sample/two_ways.sql'

section "45.7 How do you get out again?"
run 'duckdb < sample/leaving.sql'

section "45.8 A table for deciding"
run 'python choose.py'

section "45.9 What is rented stands in a file"
run 'python rent.py plan'
run 'diff wanted.toml better/wanted.toml'
run 'cp better/wanted.toml wanted.toml'
run 'python rent.py plan'
run 'python rent.py apply'
run 'python rent.py give-back computer.trial-2'
run 'python rent.py plan'

section "45.10 Proving it"
run 'python prove.py'
run 'python -m pytest -q'

section "Three questions of your own"
run 'duckdb < answers/more_branches.sql'
run 'python three_ways.py --sleep 5'

section "Your own piece"
run 'python yours.py sample/first_try'
run 'python yours.py sample/water'

section "Break it on purpose"
run 'python answers/without_a_block.py'
run 'python rent.py plan'
run 'python answers/keep.py'
run 'cp better/wanted.toml wanted.toml'
run 'python answers/creeping.py'

section "Second reading B: the file and the world"
run 'python answers/by_hand.py'
run 'python rent.py plan'
