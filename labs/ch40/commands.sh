#!/usr/bin/env bash
# Chapter 40 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch40 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "40.1 A day on which nothing happened"
run 'bash begin.sh'
run 'head -n 6 lists/2027-02-02.csv'
run 'grep 2027-02-02 ours.csv'
run 'head -n 6 lists/2027-02-01.csv'

section "40.4 A question whose answer should be empty"
run 'python look.py 2026-11-11'
run 'python look.py 2026-11-12'
run 'python look.py all checks/02_everybody_is_there.sql'
run 'python look.py all checks/04_nothing_is_blank.sql'
run 'head -n 2 lists/2026-12-17.csv'

section "40.5 A check is right when its list is right"
run 'python look.py all checks/01_a_list_came.sql'
run 'echo "2026-12-28,Boxing Day" >> holidays.csv'
run 'duckdb lists.duckdb < load.sql'
run 'python look.py all checks/01_a_list_came.sql'

section "40.6 Unusual is not wrong"
run 'python look.py all unusual/far_from_usual.sql'
run 'python look.py all checks/05_ten_per_cent_at_most.sql'

section "40.7 Ask somebody else"
run 'python look.py all checks/06_the_list_adds_up.sql'
run 'python look.py all checks/07_as_we_paid.sql'
run 'python look.py all checks/08_as_it_was_yesterday.sql'

section "40.8 Put it aside, and do not throw it away"
run 'python let_in.py all'
run "duckdb lists.duckdb -c \"SELECT day, outcome, came, let_in, aside, why FROM evenings WHERE outcome <> 'let in' ORDER BY day\""
run "duckdb lists.duckdb -c \"SELECT * EXCLUDE (shares, settled), DATE '2027-02-03' - day AS days_here FROM aside ORDER BY ALL\""
run "echo '2026-12-08,GARDENAGRO,24.00,Ada,\"a point slipped, says the exchange\"' >> decisions.csv"
run 'python let_in.py 2026-12-08'
run "duckdb lists.duckdb -c \"FROM prices WHERE symbol = 'GARDENAGRO' AND day = '2026-12-08'\" -c \"SELECT day, symbol, close, settled FROM aside WHERE symbol = 'GARDENAGRO'\""

section "40.9 Before, and after"
run 'python before_after.py'

section "40.10 Proving it"
run 'duckdb lists.duckdb < account.sql'
run 'cat asked.csv >> decisions.csv'
run 'cp sent_again/*.csv lists/'
run 'duckdb lists.duckdb < load.sql'
run 'python let_in.py all'
run 'duckdb lists.duckdb < account.sql'
run "duckdb lists.duckdb -c \"COPY (FROM prices ORDER BY ALL) TO 'once.csv'\""
run 'python let_in.py all'
run "duckdb lists.duckdb -c \"COPY (FROM prices ORDER BY ALL) TO 'twice.csv'\""
run 'cmp once.csv twice.csv && echo "the same prices"'
run 'python -m pytest -q'

section "Three questions of your own"
run 'bash begin.sh | head -n 1'
run 'python look.py all answers/the_money_fits.sql | tail -n 1'
run "sed 's/0\\.03/0.02/' answers/the_money_fits.sql > nearer.sql"
run 'python look.py all nearer.sql | tail -n 1'
run 'python look.py 2027-01-21 answers/the_money_fits.sql'
run 'python look.py 2027-01-21 nearer.sql'
run 'sed "s/^MOST_ASIDE = 2 /MOST_ASIDE = 0 /" let_in.py > strict.py'
run 'python strict.py all'
run 'sed "s/^MOST_ASIDE = 2 /MOST_ASIDE = 20 /" let_in.py > patient.py'
run 'python patient.py all'
run "duckdb lists.duckdb -c \"SELECT day, outcome, came, let_in, aside FROM evenings WHERE outcome = 'let in, not all' ORDER BY day\""
run 'python look.py all answers/we_were_there.sql'
run "duckdb lists.duckdb -c \"SELECT count(DISTINCT day) AS days_with_a_trade_of_ours, count(*) AS trades FROM ours\""

section "Your own piece"
run 'python yours.py sample/first_try'
run 'python yours.py sample/cash_book'

section "Break it on purpose, 1"
run "sed 's/deals/naira/g' checks/06_the_list_adds_up.sql > asleep.sql"
run 'python look.py all asleep.sql'
run "duckdb lists.duckdb -c \"SELECT sum(naira) AS sum_of_the_list, sum(naira) <> 1000 AS is_it_different FROM came WHERE day = '2026-12-17'\""

section "Break it on purpose, 2"
run "sed -i 's/if not: say so/if not: hold back/' checks/08_as_it_was_yesterday.sql"
run 'python let_in.py all'
run "duckdb lists.duckdb -c \"SELECT day, why FROM evenings WHERE outcome = 'held back' ORDER BY day\""
run "sed -i 's/if not: hold back/if not: say so/' checks/08_as_it_was_yesterday.sql"

section "Second reading A. One person, twice"
run 'python people.py few'
run 'python people.py many 2> /dev/null'

section "Second reading B. Is a check any good?"
run 'python let_in.py all'
run 'python any_good.py rang'
run 'python any_good.py small'
