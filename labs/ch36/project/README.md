# Naija Markets Data Platform

My running project for *The Data Engineering Path*. It collects, keeps and checks data about Nigerian
markets, and answers questions from it.

## Sources

| Source | Where it comes from | What we agreed |
| --- | --- | --- |
| Exchange rates | Central Bank of Nigeria, every list since December 2001 | `agreements/cbn_history.json` |
| Inflation | National Bureau of Statistics, as the Central Bank lists it | `agreements/cbn_inflation.json` |
| Closing prices | Invented lists, in the form that an exchange uses | `docs/reading-rules.md` |
| Our own clients, companies, trades and orders | Invented. A brokerage in Lagos | `agreements/`, one file for each |

## The way through

1. **`raw/`** holds every file exactly as it came, in a folder for its source, its day and its copy.
   Nothing in it is ever changed. `raw/arrived.csv` has the fingerprints.
2. **`agreements/`** says what each file must look like. `src/agree.py` lets it in, or refuses it.
3. **`work/`** holds what was let in, as Parquet, and the database. All of it can be made again.
4. **`reports/`** and **`checks/`** hold the questions.
5. **`share/`** holds the tables that other people may have, as Parquet. `docs/layout.md` says how they are laid down.

```
python src/fetch_list.py cbn_history      fetch a list, and keep it
bash make_db.sh                           make everything in work/ again, from raw/
bash night.sh 2027-01-22                  take in the answers up to one evening, and make again what they touch
dbt ls --select dim_branch+               what hangs on a table?
duckdb work/markets.duckdb < reports/dollar_beside_prices.sql
python -m pytest -q
```

## Rules

- No passwords and no keys in Git, not even for a minute.
- No data in Git. Only `raw/arrived.csv` is there, so that everybody can check their copy.
- Nobody edits a file in `raw/`. If it is wrong, ask the sender for a better one, and keep both.
- One change, one commit, with a message that says what it is for.
- Nothing is written over. A new file gets its name when it is complete (src/safely.py).
- Every Friday the second copy is brought up to date: `python src/second_copy.py send`, then `check`.
- The tables of the star are made by dbt, from the files in `models/`. Each file says what it needs, so there is no list of the order. Nobody changes a row in them by hand.
