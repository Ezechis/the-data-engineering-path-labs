#!/usr/bin/env bash
# Make the project's database again, from the files. Run it from the project's folder.
set -eu
rm -f work/markets.duckdb
cat sql/clients.sql sql/trades.sql sql/orders.sql sql/rates.sql sql/load.sql | duckdb work/markets.duckdb
echo "made work/markets.duckdb"
