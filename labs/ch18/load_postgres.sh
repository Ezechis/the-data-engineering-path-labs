#!/usr/bin/env bash
# Make and fill this lab's tables in the practice database of Lab 11. Run it from labs/ch11:
#
#     bash ../ch18/load_postgres.sh

set -eu
here="$(dirname "$0")"
bash sql.sh -q < "$here/tables.sql"
for pair in clients:clients securities:securities trades:trades orders:orders client_emails:client_emails fx_rate:rates; do
    bash sql.sh -c "\copy ${pair%%:*} FROM STDIN CSV HEADER" < "$here/data/${pair##*:}.csv"
done
