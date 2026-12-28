#!/usr/bin/env bash
# Make the project's database again, from the files. Run it from the project's folder.
set -eu
for list in cbn_history cbn_inflation; do
    if [ ! -f "raw/$list.json" ]; then
        echo "raw/$list.json is not here. Run python src/$list.py first" >&2
        exit 1
    fi
done
rm -f work/markets.duckdb
cat sql/clients.sql sql/trades.sql sql/orders.sql sql/rates.sql sql/published.sql sql/inflation.sql sql/views.sql \
    sql/load.sql sql/history.sql sql/load_inflation.sql | duckdb work/markets.duckdb
echo "made work/markets.duckdb"
