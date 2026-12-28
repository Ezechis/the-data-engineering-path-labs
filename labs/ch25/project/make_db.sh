#!/usr/bin/env bash
# Make the project's database again, from what is in raw/. Run it from the project's folder.
set -eu
python src/land.py check
for source in clients securities trades orders cbn_history cbn_inflation; do
    python src/agree.py "agreements/$source.json" "$(python src/land.py newest $source)" "work/$source.parquet"
done
python src/read_prices.py work $(python src/land.py newest price_lists --each-day)
rm -f work/markets.duckdb
cat sql/clients.sql sql/trades.sql sql/orders.sql sql/rates.sql sql/published.sql sql/inflation.sql sql/prices.sql \
    sql/views.sql sql/load.sql sql/history.sql sql/load_inflation.sql sql/load_prices.sql | duckdb work/markets.duckdb
echo "made work/markets.duckdb"
