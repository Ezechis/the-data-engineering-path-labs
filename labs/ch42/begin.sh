#!/usr/bin/env bash
# Put everything back to the beginning: the firm's tables as they were on Thursday evening, 25 February 2027.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf in deliveries firm.duckdb new.duckdb asked.csv asked_in_march.csv catalogue.md
cp first/*.sql tables/
cp first/labels.yml .
python make_firm.py
python build.py
