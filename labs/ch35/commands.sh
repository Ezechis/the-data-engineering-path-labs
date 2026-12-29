#!/usr/bin/env bash
# Chapter 35 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch35 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

office() { run "python office.py until \"2027-01-$1\""; }
steps() { local file=$1; shift; for number in "$@"; do ask "$file" "Step $number"; done; }
page() { run 'duckdb page.duckdb < page_by_day.sql'; }
t1355() { run "duckdb trades.duckdb -c \"SELECT quantity, changed_at FROM trades WHERE trade_id = 'T-1355'\""; }

section "35.1 Three times Thursday"
run 'bash begin.sh'
for _ in 1 2 3; do run 'python tunde.py'; done
page

section "35.4 Which day is it?"
DATABASE=:memory:
steps clock.sql 1

section "35.5 One day, and the whole of it"
run 'python day.py 2027-01-12 2027-01-13 2027-01-14'
run 'python day.py 2027-01-14'
page
office "12 18:00"
run 'python day.py 2027-01-12'
office "15 09:00"
DATABASE=page.duckdb
sql() { duckdb page.duckdb -c "ATTACH IF NOT EXISTS 'office.duckdb' AS office (READ_ONLY); $1" 2>&1 | tr -d '\r'; }
steps pairs.sql 1 2 3
run 'python day.py 2027-01-12'

section "35.6 Some rows, and old news"
run 'python put_in.py upsert.sql answers/2027-01-12.csv'
run 'python put_in.py upsert.sql answers/2027-01-13.csv'
t1355
run 'python put_in.py upsert.sql answers/2027-01-12.csv'
t1355
run 'command diff upsert.sql careful.sql'
run 'python put_in.py careful.sql answers/2027-01-13.csv'
run 'python put_in.py careful.sql answers/2027-01-12.csv'
t1355
sql() { duckdb trades.duckdb -c "$1" 2>&1 | tr -d '\r'; }
steps whole_day.sql 1 2

section "35.7 Every version"
sql() { duckdb page.duckdb -c "$1" 2>&1 | tr -d '\r'; }
steps versions.sql 1 2 3 4 5 6

section "35.8 The book of the runs"
office "15 09:30"
run 'python day.py 2027-01-14'
run "duckdb page.duckdb -c \"SELECT * FROM runs WHERE day = '2027-01-14'\""

section "35.9 Catching up"
run 'python day.py missing 2027-01-14'
run 'python day.py missing 2027-01-14'
page

section "35.10 Proving it"
run 'python day.py 2027-01-14 --dark'
run "duckdb page.duckdb -c \"SELECT sum(trades)::INTEGER AS trades, sum(naira) AS naira FROM sales WHERE day = '2027-01-14'\""
run 'mv page.duckdb first_page.duckdb'
run 'python day.py 2027-01-14 2027-01-13 2027-01-12 2027-01-11 2027-01-08 2027-01-07 2027-01-06 2027-01-05 2027-01-04'
run 'duckdb < same_page.sql'
run 'python -m pytest -q'

section "Worked answers"
run 'duckdb first_page.duckdb < answers.sql'

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/visits_day.sql'

section "Break it on purpose"
note "1. No BEGIN and no COMMIT"
run "sed -e '/\"BEGIN\"/d' -e '/\"COMMIT\"/d' day.py > careless.py"
run 'python careless.py 2027-01-14 --dark'
run "duckdb page.duckdb -c \"SELECT count(*) AS rows_of_thursday FROM sales WHERE day = '2027-01-14'\""
run 'python day.py 2027-01-14'
note "2. A day that is not over"
office "15 14:00"
run 'python day.py 2027-01-15'
office "15 18:00"
run 'python day.py missing 2027-01-15'
run 'python day.py 2027-01-15'

section "Second reading A. The answer that got lost"
run 'python pay.py 0004127 49000'
run 'python pay.py 0013350 49000 --number P-88'

section "Second reading B. What comes late"
run 'rm page.duckdb'
run 'bash mornings.sh 5 14'
office "14 17:00"
sql() { duckdb page.duckdb -c "ATTACH IF NOT EXISTS 'office.duckdb' AS office (READ_ONLY); $1" 2>&1 | tr -d '\r'; }
steps late.sql 1
run 'python day.py 2027-01-04 2027-01-07 2027-01-12'
steps late.sql 1 2
