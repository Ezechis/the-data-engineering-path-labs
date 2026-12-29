#!/usr/bin/env bash
# Make the project's database again, from what is in raw/. Run it from the project's folder.
# The old one stays, and answers questions, until the new one is complete and has been checked.
set -euo pipefail
tables=(sql/{clients,trades,branches,holdings,slips,orders,rates,published,inflation,prices,views,load,history,load_inflation,load_prices,answers_in,load_answers}.sql)

# 1. Is everything here? Nothing is touched before that is certain.
for file in "${tables[@]}"; do
    [ -f "$file" ] || { echo "MISSING: $file. Nothing was built" >&2; exit 1; }
done
python src/land.py check
sources=(clients securities orders branches contract_notes
         opening_holdings month_ends public_holidays slips cbn_history cbn_inflation)
for source in "${sources[@]}"; do
    python src/agree.py "agreements/$source.json" "$(python src/land.py newest $source)" "work/$source.parquet"
done
python src/play.py
python src/read_prices.py work $(python src/land.py newest price_lists --each-day)

# 2. Build beside the old one. What an earlier build has left under the new name is in nobody's way.
rm -f work/new.duckdb work/new.duckdb.wal
cat "${tables[@]}" | duckdb -bail work/new.duckdb
python src/client_history.py --in work/new.duckdb
python src/materialize.py --in work/new.duckdb

# 3. Does the new one answer, and are the answers right?
python src/check_answers.py --in work/new.duckdb > work/checked.txt || { cat work/checked.txt >&2; exit 1; }

# 4. Only now does it get the old one's name.
python src/safely.py work/new.duckdb work/markets.duckdb
echo "made work/markets.duckdb"
