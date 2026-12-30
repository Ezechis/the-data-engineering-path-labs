# Naija Markets Data Platform

My running project for *The Data Engineering Path*. It collects, keeps and checks data about Nigerian
markets, and answers questions from it.

## Sources

| Source | Where it comes from | What we agreed |
| --- | --- | --- |
| Exchange rates | Central Bank of Nigeria, every list since December 2001 | `agreements/cbn_history.json` |
| Inflation | National Bureau of Statistics, as the Central Bank lists it | `agreements/cbn_inflation.json` |
| Closing prices | Invented lists, in the form that an exchange uses | `docs/reading-rules.md` |
| What was dealt on the whole exchange | The exchange's list of each day, one line at a time. Invented | `contracts/exchange_list.json` |
| Our own clients, companies, trades and orders | Invented. A brokerage in Lagos | `agreements/`, one file for each |

## The way through

1. **`raw/`** holds every file exactly as it came, in a folder for its source, its day and its copy.
   Nothing in it is ever changed. `raw/arrived.csv` has the fingerprints.
2. **`agreements/`** says what each file must look like. `src/agree.py` lets it in, or refuses it. **`contracts/`** has the two agreements that somebody else has signed as well.
3. **`work/`** holds what was let in, as Parquet, and the database. All of it can be made again.
4. **`reports/`** and **`checks/`** hold the questions.
5. **`rights/`** says what each program may do in the depot.
6. **`rent/`** says what we would rent, what it would cost, and which numbers we reckon with. Nothing is rented.
7. **`lake/`** remembers what our trades looked like on every evening. `docs/the-lake.md` says what is in it, and what never gets in.
8. **`share/`** holds the tables that other people may have, as Parquet. `docs/layout.md` says how they are laid down, and `docs/who-reads.csv` who reads them.

```
python src/fetch_list.py cbn_history      fetch a list, and keep it
bash make_db.sh                           make everything in work/ again, from raw/
bash flow/foreman.sh begin                  the evening, by itself: the office, the tables, the exchange, our part
bash flow/foreman.sh diary                  what has it done?
bash night.sh 2027-01-22                   the tables of one evening, by hand
python src/market.py take ~/exchange/2027-01-22.csv    add up the exchange's list of one day
python src/market.py ours                 our part of the market
python src/look.py 2027-01-22              can this evening be true? checks/evening/ has the questions
python src/watch.py 2027-02-15             is everything there that should be? checks/watch/ has the questions
python src/lake.py keep 2027-02-16         write down what this evening looks like. The foreman does it
python src/lake.py close 2027-01           give a month that was shown to somebody a name
python src/lake.py month 2027-01           print it as it was then, with today's beside it
python src/whose.py whom trades.price_ngn  who has to know if this column changes?
python src/whose.py page                  write docs/catalogue.md again: every table, what it is, and whose
python src/rights.py all                  which program may do what in the depot?
python src/cost.py                        what does a month cost? The word page after it writes docs/what-it-costs.md
python src/wish.py                        may we rent what stands in rent/wanted.toml, and for how much?
dbt ls --select dim_branch+               what hangs on a table?
duckdb work/markets.duckdb < reports/dollar_beside_prices.sql
mypy && ruff check                        let two readers look at every program
python -m pytest -q
bash check.sh                             all of this for the last commit, on a clean copy
git push shared main                      send it to the shared copy. The gate there asks once more
```

## Rules

- No passwords and no keys in Git, not even for a minute.
- No data in Git. Only `raw/arrived.csv` is there, so that everybody can check their copy.
- Nothing is rented that does not stand in `rent/wanted.toml`, and no number stands in `rent/numbers.csv` without a word on where it comes from.
- Nobody edits a file in `raw/`. If it is wrong, ask the sender for a better one, and keep both.
- What is too large to keep goes by one line at a time. `docs/which-tool.md` says when we use which tool.
- `pyproject.toml` has a list of the programs that the two readers still complain about. It only gets shorter.
- One change, one commit, with a message that says what it is for.
- Nothing gets into the shared `main` that has not been through the gate, whoever made it. What the gate cannot ask is in `docs/review.md`.
- A mistake that somebody has found becomes a test, and that test is red before anything is mended.
- What works at night has a name. `docs/release.md` says how a version is let out, and how we get back.
- Nobody uses an evening before it was looked at. `docs/looking.md` says what is asked, and what to do when an evening is held back.
- What is put aside is kept, and somebody asks about it. `docs/put-aside.csv` has the answers.
- Nothing is written over. A new file gets its name when it is complete (src/safely.py).
- At half past seven somebody asks whether the evening is there, and that is not the foreman. `docs/when-it-rings.md` says who is told, and what to do.
- When something went wrong, `docs/what-happened/` says how it could, and what we have changed. It names no culprit.
- A new table gets a line in `docs/tables.md` and one in `docs/who-answers.csv` on the same day. The gate asks for both.
- Before a column changes, ask `src/whose.py whom`. What others rely on keeps its old name beside the new one until nobody uses it.
- When a page has gone out of the house, its version gets a name on the same day: `src/lake.py close`. No client's name ever gets into `lake/`.
- Nobody has to remember the evening. `flow/evening.py` says what needs what, and `docs/evening.md` what to do when it has stopped.
- Each program that goes to the depot has a card of its own, and no card may do everything. `rights/meant.csv` says what we mean, and the gate asks whether the files in `rights/` say the same.
- Every Friday the second copy is brought up to date, with the lake in it: `python src/second_copy.py send`, then `check`, with the sender's key.
- The tables of the star are made by dbt, from the files in `models/`. Each file says what it needs, so there is no list of the order. Nobody changes a row in them by hand.
