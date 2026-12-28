#!/usr/bin/env bash
# Make the project's database again, from the files. Run it from the project's folder.
set -eu
if [ ! -f raw/cbn_history.json ]; then
    echo "raw/cbn_history.json is not here. Run python src/cbn_history.py first" >&2
    exit 1
fi
rm -f work/markets.duckdb
cat sql/clients.sql sql/trades.sql sql/orders.sql sql/rates.sql sql/published.sql sql/views.sql \
    sql/load.sql sql/history.sql | duckdb work/markets.duckdb
echo "made work/markets.duckdb"
