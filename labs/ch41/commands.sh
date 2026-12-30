#!/usr/bin/env bash
# Every command of Lab 41, in the order of the chapter. It works on a copy of this folder.
#
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "41.1 Is Kano closed?"
run 'bash begin.sh'
run 'duckdb month.duckdb < sample/total.sql'
run 'duckdb month.duckdb < old_watch.sql'
run "duckdb month.duckdb -c \"FROM messages WHERE about = 'a branch'\""
run "duckdb month.duckdb -c \"SELECT count(*) + 1 AS its_number FROM messages WHERE moment < '2027-02-04 17:00'\""

section "41.3 What is worth looking at"
run "duckdb month.duckdb -c \"FROM runs WHERE evening = '2027-02-12'\""

section "41.4 Nothing has come"
run 'duckdb month.duckdb < sample/how_patient.sql'
run 'duckdb month.duckdb < sample/how_quiet.sql'
run 'python watch.py look "2027-02-04 14:30"'

section "41.5 Behind"
run 'duckdb month.duckdb < sample/queue.sql'

section "41.6 Uneven"
run 'python watch.py look "2027-02-09 16:00"'

section "41.7 Later than promised"
run 'duckdb month.duckdb < sample/evenings.sql'
run 'python watch.py look "2027-02-11 19:30"'
run 'duckdb month.duckdb < sample/growing.sql'

section "41.8 One message that mattered"
run 'duckdb month.duckdb < sample/less.sql'

section "41.9 What a message has to say"
run 'cat pages/quiet.md'

section "41.10 Who watches the watch?"
run 'python watch.py play --dies "2027-02-08 10:00" | grep -v "^    "'
run 'python alive.py "2027-02-08 12:00"; echo "exit code $?"'
run 'python alive.py "2027-02-15 09:20"; echo "exit code $?"'

section "41.12 Proving it"
run 'python watch.py play'
run 'python alive.py "2027-02-15 09:20"'
run 'python watch.py morning "2027-02-10 08:00"'
run 'python watch.py morning "2027-02-04 08:00"'
run 'python -m pytest -q'

section "Three questions of your own"
run 'python watch.py look "2027-02-05 16:00" --checks answers/first'
run 'python watch.py look "2027-02-05 16:00" --checks answers/second'
run 'sed "s/^QUIET = timedelta(days=1) /QUIET = timedelta(hours=1) /" watch.py > forgetful.py'
run 'python forgetful.py play | grep -v "^    "'

section "Your own piece"
run 'python yours.py sample/first_try'
run 'python yours.py sample/light'

section "Break it on purpose"
run 'cp checks/1_quiet.sql kept.sql'
run 'cp sample/with_nights.sql checks/1_quiet.sql'
run 'python watch.py play | grep "Tell"'
run 'cp kept.sql checks/1_quiet.sql'
run 'mv pages/late.md pages/when_the_page_is_late.md'
run 'python -m pytest -q --tb=no'
run 'mv pages/when_the_page_is_late.md pages/late.md'

section "Second reading"
run 'duckdb month.duckdb < sample/budget.sql'
run 'duckdb month.duckdb < sample/one_evening.sql'
