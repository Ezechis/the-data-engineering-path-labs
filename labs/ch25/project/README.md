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

```
python src/fetch_list.py cbn_history      fetch a list, and keep it
bash make_db.sh                           make everything in work/ again, from raw/
duckdb work/markets.duckdb < reports/dollar_beside_prices.sql
python -m pytest -q
```

## Rules

- No passwords and no keys in Git, not even for a minute.
- No data in Git. Only `raw/arrived.csv` is there, so that everybody can check their copy.
- Nobody edits a file in `raw/`. If it is wrong, ask the sender for a better one, and keep both.
- One change, one commit, with a message that says what it is for.
