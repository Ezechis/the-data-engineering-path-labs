#!/usr/bin/env bash
# Every command of Lab 43, in the order of the chapter. It works on a copy of this folder.
#
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "43.1 Forty computers in Oregon"
run 'bash begin.sh'
run 'duckdb < sample/weekend.sql'

section "43.4 Where does it stand?"
run 'python far.py'

section "43.5 Which card opens which door"
run 'cat rights/reader.json'
run 'python rights.py all'
run 'python rights.py why reader "read what is shared"'
run 'python rights.py why reader "read the clients"'
run 'python rights.py why evening "delete a list"'
run 'python rights.py compare'
run 'diff rights/evening.json better/evening.json'
run 'cp better/evening.json rights/'
run 'python rights.py compare'

section "43.6 A key that is good for an hour"
run 'python keys.py lend evening "2027-03-30 18:00" > key.txt'
run 'cat key.txt'
run 'python keys.py open $(cat key.txt)'
run 'python keys.py ask $(cat key.txt) "2027-03-30 18:40" "read a list"'
run 'python keys.py ask $(cat key.txt) "2027-03-30 18:40" "rent a computer"'
run 'python keys.py ask $(cat key.txt) "2027-03-30 19:05" "read a list"'
run 'python keys.py change $(cat key.txt) until "2027-12-31 23:59" > longer.txt'
run 'python keys.py open $(cat longer.txt)'
run 'python keys.py ask $(cat longer.txt) "2027-03-30 19:05" "read a list"'

section "43.7 What goes out through the door"
run 'duckdb < sample/out_of_the_door.sql'

section "43.8 By the month, or by the minute"
run 'duckdb < sample/month_or_minute.sql'

section "43.9 In which country is it?"
run 'duckdb < sample/abroad.sql'

section "43.10 The meter, and somebody who looks at it"
run 'duckdb < sample/warnings.sql'
run 'duckdb < sample/whose.sql'

section "43.11 Proving it"
run 'python prove.py'
run 'diff meant.csv better/meant.csv'
run 'cp better/*.csv .'
run 'python rights.py compare'
run 'python prove.py'
run 'python -m pytest -q'

section "Three questions of your own"
run 'cp answers/visitor.json rights/'
run 'cp answers/cards_with_visitor.csv cards.csv'
run 'python rights.py why visitor "read what is shared"'
run 'python rights.py why visitor "read the clients"'
run 'duckdb < answers/without_the_trial.sql'
run 'python far.py 20'
run 'bash begin.sh'

section "Your own piece"
run 'python yours.py sample/first_try'
run 'python yours.py sample/parish_hall'

section "Break it on purpose"
run 'cp better/evening.json rights/'
run 'diff rights/never.json answers/never.json'
run 'cp answers/never.json rights/'
run 'python rights.py compare'
run 'cp first/rights/evening.json rights/'
run 'python rights.py compare'
run 'python rights.py why evening "delete a list"'
run 'bash begin.sh'
run 'python keys.py lend evening "2027-03-30 18:00" --to reader'

section "Second reading"
run 'cat first/rights/doorstep.json'
run 'cp answers/cards_with_doorstep.csv cards.csv'
run 'python rights.py why evening "read the clients"'
run 'python rights.py why evening "read the clients" --from laptop'
