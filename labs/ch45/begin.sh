#!/usr/bin/env bash
# Put everything back to Wednesday morning, 5 May 2027. It may be run at any time.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf in rented.json remembered.json
python make_april.py
cp first/march.csv first/bill.csv first/hours.csv first/invoice.csv first/two_ways.csv first/leaving.csv in/
cp first/prices.csv first/offers.csv first/musts.csv first/wanted.toml first/rented.json first/remembered.json .
echo "Wednesday, 5 May 2027. In April the warehouse was asked $(($(wc -l < in/april.csv) - 1)) questions."
