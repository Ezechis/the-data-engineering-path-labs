#!/usr/bin/env bash
# Chapter 36 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch36 folder, with the environment of labs/ch23 switched on and dbt in it:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
rm -rf target logs mine
export DBT_USE_COLORS=false

last_days() { run 'duckdb store.duckdb < last_days.sql'; }
look() { DATABASE=store.duckdb; ask look.sql "Step $1"; }
all_of_dbt() {
    # Without the time of day, the seconds, and the lines that only say what is about to begin.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | tr -d '\r' | sed -E -e 's/^[0-9:]{8} ? ?//' -e '/ START /d' -e '/^Unable to do partial parsing/d' -e '/^\[HINT\]/d' -e '/^$/d' \
        -e 's/ in [0-9.]+s\]/]/' -e 's/ in [0-9]+ hours .*seconds.*$/ in … seconds./' -e '/(models|checks|target)\\/s#\\#/#g'
    printf '\n'
}
short_dbt() {
    # And without the lines that are the same each time.
    all_of_dbt "$1" | sed -E -e '/^(Running with|Registered adapter|Found|Concurrency|Finished running)/d'
}

section "36.1 One day behind"
run 'bash begin.sh'
run 'cat list.txt'
run 'python evening.py 2027-01-18'
run 'python make.py'
last_days
run 'python make.py'
last_days
run 'python evening.py 2027-01-19'
run 'python make.py'
last_days

section "36.3 Let each table say what it needs"
run 'command diff tables/app_page.sql models/app_page.sql'
run 'python graph.py needs'
run 'python graph.py order'
run 'python evening.py 2027-01-20'
run 'python graph.py make'
last_days
run 'python evening.py 2027-01-15 --in empty.duckdb'
run 'python make.py --in empty.duckdb'
run 'python graph.py make --in empty.duckdb'

section "36.4 What hangs on what"
run 'python graph.py above app_page'
run 'python graph.py below newest_trades'
run 'python graph.py order --models circle'

section "36.5 The same files, and a program that many people use"
all_of_dbt 'dbt run'
run 'cat target/compiled/brokerage/models/app_page.sql'
short_dbt 'dbt ls --resource-type model --select newest_trades+'

section "36.6 Is each table what it says?"
short_dbt 'dbt build'
run 'python evening.py 2027-01-21'
run "duckdb store.duckdb -c \"INSERT INTO branches VALUES ('KAN', 'Kano, new office')\""
short_dbt 'dbt build'
look 1
last_days
run "duckdb store.duckdb -c \"DELETE FROM branches WHERE branch = 'Kano, new office'\""
short_dbt 'dbt build'
last_days

section "36.7 How a table is kept"
run 'cp later/sales_lines.sql models/'
run 'cp store.duckdb thursday.duckdb'
run 'python evening.py 2027-01-22'
short_dbt 'dbt run'
short_dbt 'dbt run'

section "36.8 Words beside the table"
look 2

section "36.10 Proving it"
run 'cp store.duckdb by_night.duckdb'
short_dbt 'dbt run --full-refresh'
run 'duckdb < same.sql'
run 'python -m pytest -q'

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/month_page.sql'

section "Break it on purpose"
note "1. A name where a ref should be"
run 'cp thursday.duckdb store.duckdb'
run 'cp models/app_page.sql good_app_page.sql'
run 'cp tables/app_page.sql models/'
run 'python evening.py 2027-01-22'
short_dbt 'dbt run'
last_days
run 'duckdb store.duckdb < answers.sql'
run 'mv good_app_page.sql models/app_page.sql'
short_dbt 'dbt run'
run 'duckdb store.duckdb < answers.sql'
note "2. A new rule for old rows"
run "sed -i 's/Not known/Not told/' models/sales_lines.sql"
short_dbt 'dbt run'
look 3
short_dbt 'dbt run --full-refresh'
look 3
run "sed -i 's/Not told/Not known/' models/sales_lines.sql"
note "3. A check that goes on failing"
run 'cp thursday.duckdb store.duckdb'
run 'python evening.py 2027-01-22'
run "duckdb store.duckdb -c \"INSERT INTO branches VALUES ('KAN', 'Kano, new office')\""
short_dbt 'dbt build'
run "duckdb store.duckdb -c \"DELETE FROM branches WHERE branch = 'Kano, new office'\""
short_dbt 'dbt build'
short_dbt 'dbt build --full-refresh'

section "Second reading A. A photograph every evening"
run 'mkdir -p snapshots && cp later/clients_seen.yml snapshots/'
for day in 18 19 20; do
    run "duckdb -cmd \"SET VARIABLE evening = '2027-01-$day'\" store.duckdb < clients.sql"
    short_dbt 'dbt snapshot'
done
for number in 1 2 3; do ask seen.sql "Step $number"; done

section "Second reading B. One rule for many tables"
run 'mkdir -p macros && cp later/adds_up.sql macros/ && cp later/about.yml models/'
short_dbt 'dbt test --select naira_adds_up trades_add_up'
run 'cat target/compiled/brokerage/models/about.yml/naira_adds_up.sql'
