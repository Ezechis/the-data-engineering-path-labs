#!/usr/bin/env bash
# Chapter 38 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch38 folder, with the environment of this lab switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "38.1 To the kobo"
run 'bash begin.sh'
run 'cat crontab.txt'
run 'python cron.py crontab.txt 2027-01-25 2027-01-29'
run 'python letters.py 0060214'

section "38.4 A plan"
run 'bash begin.sh'
run 'python foreman.py --plan'
run 'python foreman.py'
run 'head -n 7 diary.csv'

section "38.5 Is it there yet?"
run 'python town.py "2027-01-28 18:45"; python door.py'
run 'python town.py "2027-01-28 19:00"; python door.py'
run 'python door.py closing-2027-01-28.csv'
run 'python town.py "2027-01-28 19:10"; python door.py'
run 'python town.py "2027-01-28 17:45"; python foreman.py 2027-01-28'

section "38.6 Again, or not?"
run 'python town.py "2027-01-26 17:45"; python foreman.py 2027-01-26'
run 'python town.py "2027-01-29 17:45"; python foreman.py 2027-01-29; echo "exit code $?"'
run 'python town.py "2027-01-29 20:35"; python foreman.py 2027-01-29; echo "exit code $?"'
run 'python foreman.py 2027-01-29 --again prices; echo "exit code $?"'

section "38.7 On which days?"
run 'cat holidays.csv'
run 'python days.py 2024-04-08 2024-04-12'

section "38.8 The evening that never was"
run 'python town.py "2027-01-27 17:45"; python foreman.py 2027-01-27; echo "exit code $?"'
run 'tail -n 2 diary.csv'
run 'python town.py "2027-01-27 20:40"; python foreman.py 2027-01-27'
run 'bash begin.sh; python town.py "2027-01-28 09:00"; python foreman.py'
run 'ls post.csv'

section "38.9 The same plan in Dagster"
run 'bash begin.sh; python in_dagster.py 2027-01-25'
run 'python town.py "2027-01-26 17:45"; python in_dagster.py 2027-01-26'
run 'python town.py "2027-01-29 17:45"; python in_dagster.py 2027-01-29; echo "exit code $?"'

section "38.10 Proving it"
run 'bash begin.sh'
run 'cat crontab_foreman.txt'
run 'python cron.py crontab_foreman.txt 2027-01-25 2027-01-29'
run 'python letters.py 0060214'
run 'python -m pytest -q'

section "Three questions of your own"
run 'bash begin.sh; cp plan.toml plan_old.toml'
run "sed 's/21:00/19:00/' plan_old.toml > plan.toml"
run 'python town.py "2027-01-28 17:45"; python foreman.py 2027-01-28; echo "exit code $?"'
run 'python town.py "2027-01-28 19:15"; python foreman.py 2027-01-28 --again prices'
run 'bash begin.sh; cp week.csv week_old.csv'
run 'echo "2027-01-25,dark,18:02,18:30" >> week.csv'
run 'python foreman.py; echo "exit code $?"'
run 'python town.py "2027-01-25 18:30"; python foreman.py'
run 'cut -d, -f 1,4 post.csv'

section "Your own piece"
run 'python yours.py sample/first_try.toml'
run 'python yours.py sample/good_plan.toml'

section "Break it on purpose 1. A plan that goes round in a circle"
run 'bash begin.sh; cp plan.toml plan_old.toml'
run "sed 's/\"prices\"/\"letters\"/' plan_old.toml > plan.toml"
run 'python foreman.py'

section "Break it on purpose 2. Left out is not done"
run "bash begin.sh; sed 's/, \"left out\")  /,)/' foreman.py > strict_foreman.py"
run 'grep "^SETTLED" strict_foreman.py'
run 'python strict_foreman.py; echo "exit code $?"'

section "Second reading A. Begun by something that happens"
run 'bash begin.sh; python when_it_comes.py 2027-01-28'

section "Second reading B. Which day does it mean?"
run 'python which_day.py'
run 'bash begin.sh'
