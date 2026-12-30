#!/usr/bin/env bash
# Every command of Lab 44, in the order of the chapter. It works on a copy of this folder.
#
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "44.1 Print it again"
run 'bash begin.sh'
run 'cat printed/january.txt'
run 'duckdb < sample/january.sql'
run 'cut -d, -f1-3 in/changes.csv'

section "44.3 A table is a list"
run 'duckdb < sample/first_day.sql'
run 'duckdb < sample/register.sql'

section "44.4 One line makes it true"
run 'duckdb < sample/look_first.sql'
run 'python crash.py'
run 'duckdb < sample/who_counts.sql'
run 'python two.py'

section "44.5 As it was then"
run 'python replay.py'
run 'duckdb < sample/versions.sql'
run 'duckdb < sample/january_then.sql'
run 'duckdb < sample/what_changed.sql'
run 'python prove.py'

section "44.6 Taking something back"
run 'duckdb < sample/careless.sql'
run 'duckdb < sample/take_back.sql'

section "44.7 A better name, and no paper is touched"
run 'duckdb < sample/new_name_in_folder.sql'
run 'duckdb < sample/new_name.sql'
run 'duckdb < sample/which_column.sql'

section "44.8 Many small papers"
run 'duckdb < sample/how_many.sql'
run 'python tidy.py'
run 'duckdb < sample/how_many.sql'

section "44.9 What may be thrown away?"
run 'duckdb < sample/forget.sql'
run 'python clean.py'
run 'python clean.py --really'
run 'duckdb < sample/january_then.sql'

section "44.10 Who keeps the register?"
run 'duckdb < sample/without_register.sql'

section "44.11 Proving it"
run 'python prove.py'
run 'python -m pytest -q'

section "Three questions of your own"
run 'duckdb < answers/february.sql'

section "Your own piece"
run 'python yours.py sample/first_try'
run 'python yours.py sample/levy'

section "Break it on purpose"
run 'python answers/lose_paper.py'
run 'duckdb < answers/wrong_name.sql'

section "Second reading"
run 'ls iceberg/firm/trades/metadata'
run 'duckdb < sample/iceberg.sql'
run 'duckdb < sample/iceberg_papers.sql'
