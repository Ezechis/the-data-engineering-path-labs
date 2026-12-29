#!/usr/bin/env bash
# Begin again: it is Monday 25 January, a quarter to six, and only last Friday's prices are there.
# If you have changed the plan or the week, and kept the old one beside it, the old one comes back.
set -euo pipefail
rm -rf in work second_copy diary.csv post.csv strict_foreman.py
if [ -f plan_old.toml ]; then mv plan_old.toml plan.toml; fi
if [ -f week_old.csv ]; then mv week_old.csv week.csv; fi
python town.py "2027-01-25 17:45"
mkdir -p in
python door.py closing-2027-01-22.csv > in/closing-2027-01-22.csv
