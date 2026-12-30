#!/usr/bin/env bash
# Every command of Lab 42, in the order of the chapter. It works on a copy of this folder.
#
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh

section "42.1 A better name"
run 'bash begin.sh'
run 'diff tables/dollar.sql better_name/dollar.sql'
run 'cp better_name/*.sql tables/'
run 'python build.py'
run 'duckdb firm.duckdb < drawer/friday.sql'

section "42.3 Three kinds of label"
run 'bash begin.sh'
run 'duckdb firm.duckdb -c "DESCRIBE dollar"'
run 'duckdb firm.duckdb -c "SELECT count(*) AS rows, max(day) AS newest FROM dollar"'

section "42.4 What is this table made of?"
run 'python lineage.py tables'

section "42.5 Which column goes where"
run 'python lineage.py from evening_page.dollars'
run 'python lineage.py into dollar.rate'

section "42.6 What the recipe does not say"
run 'python lineage.py into dollar_rates.currency'
run 'python lineage.py rows dollar_rates.currency'
run 'tail -n 3 asked.csv'
run 'python lineage.py asked dollar.rate'
run 'python lineage.py whom dollar.rate'

section "42.7 One book for every table"
run 'python catalogue.py page dollar'
run 'python catalogue.py find dollar'
run 'python catalogue.py gaps'

section "42.8 An agreement with two signatures"
run 'python contract.py check contracts/exchange_list-1.0.0.yaml deliveries/*.csv; echo "exit code $?"'

section "42.9 May this be changed?"
run 'python contract.py compare contracts/exchange_list-1.0.0.yaml contracts/exchange_list-draft.yaml'
run 'python contract.py compare contracts/exchange_list-1.0.0.yaml contracts/exchange_list-1.1.0.yaml'
run 'python contract.py compare contracts/exchange_list-1.1.0.yaml contracts/exchange_list-2.0.0.yaml'

section "42.10 You are somebody's exchange"
run 'cp better_name/*.sql tables/'
run 'python build.py --agreed; echo "exit code $?"'
run 'cp both_names/dollar.sql tables/'
run 'python build.py --agreed'
run 'duckdb firm.duckdb < drawer/friday.sql'
run 'python lineage.py asked dollar.rate --in asked_in_march.csv'
run 'python lineage.py asked dollar.rate --in asked_in_march.csv --since 2027-03-19'
run 'python lineage.py asked dollar.naira_per_dollar --in asked_in_march.csv'

section "42.11 Proving it"
run 'bash begin.sh'
run 'python prove.py names'
run 'python prove.py values'
run 'python lineage.py whom exchange_list.close'
run 'python -m pytest -q'

section "Three questions of your own"
run 'python lineage.py into clients.name'
run 'python lineage.py asked client_letters.name'
run 'python contract.py compare contracts/exchange_list-1.0.0.yaml answers/exchange_list.yaml'
run 'python lineage.py whom clients.city'
run 'cp answers/with_euro.sql tables/dollar.sql'
run 'python build.py --agreed'
run 'bash begin.sh'

section "Your own piece"
run 'python yours.py sample/first_try'
run 'python yours.py sample/savings_club'

section "Break it on purpose"
run 'cp better_name/*.sql tables/'
run 'python build.py'
run 'python catalogue.py gaps; echo "exit code $?"'
run 'bash begin.sh'
run 'cp answers/hidden.py .'
run 'python hidden.py'
run 'python lineage.py whom branch_days.turnover'
run "duckdb -c \"COPY (SELECT day, symbol, close * 100 AS close, deals FROM 'deliveries/2027-02-22.csv') TO 'deliveries/kobo.csv'\""
run 'head -n 3 deliveries/kobo.csv'
run 'python contract.py check contracts/exchange_list-1.0.0.yaml deliveries/kobo.csv'

section "Second reading"
run 'python lineage.py event dollar'
