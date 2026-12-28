# Lab 12 — Tables for the brokerage

You will make three tables with rules, try to get bad rows past them, and bring the tables together again. At the end, your project keeps the brokerage's records and your real exchange rates in one database.

Time: about 2 hours. You need Python 3.11 or newer, and about 50 MB of data for the download. You do not need Docker. The second reading does, and you can skip it.

> **Synthetic data.** The clients, companies and trades in `data/` are invented for teaching. The prices are not real NGX prices. The rates that you load in Part C are the real ones that you fetched.

## What is here

| File | What it holds |
| --- | --- |
| `clients.sql`, `trades.sql` | The rules: three tables |
| `load.sql` | Fills the three tables |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `refused.sql` | Seven changes that must be refused |
| `data/` | Nine clients, five companies, and the 24 trades of Chapter 5 |
| `from_python.py` | The same tables, asked from Python |
| `tests/test_tables.py` | The tests of section 12.10 |
| `tests/pricebook.py` | The test for your price book, in Part B |
| `answers/` | One way to do Part B |
| `project/` | What Part C adds to your project |
| `break/` | The tables with a rule missing, for "Break it on purpose" |
| `commands.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | DuckDB's own prompt, Ada's Part C, and the second reading in PostgreSQL, recorded on 27 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | Python 3.11 or later, and about 50 MB of data for the download |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch12` |
| **Environment** | This lab's own. You make it below |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

If `labs/ch12` is not in your copy of the lab files, bring the copy up to date with `git pull`. Then, from this folder:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
duckdb --version
```

**In Git Bash on Windows**, write `source .venv/Scripts/activate`.

The last line should print `v2.0.1`. If the shell says `duckdb: command not found`, the environment is not switched on. Run the `source` line again. You have to do that in every new window.

## How to type SQL in this Part

A line that starts with `$` is for the shell. SQL has no mark in front of it, and is typed at DuckDB's prompt, which you open with `duckdb brokerage.duckdb`. A statement ends with a semicolon. If you press Enter without one, DuckDB waits for the rest.

- Commands that start with a dot, such as `.read` and `.quit`, are for the DuckDB program. They have no semicolon.
- When a statement works and has nothing to show, DuckDB prints nothing.
- At the prompt, an error has its kind on a line of its own. In `expected_output.txt` it is on the same line as the rest.

**To begin again**, leave DuckDB with `.quit`, and delete the file `brokerage.duckdb`. Then make the tables and load them:

```
cat clients.sql trades.sql load.sql | duckdb brokerage.duckdb
```

**If you see `Could not set lock on file`** or `being used by another process`, the database is still open in another window. Close that one with `.quit`.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder and takes about a minute. If `diff` prints nothing, every line is the same.

If you run it from inside an AI assistant, DuckDB would print differently. The script switches that off.

## Part B. Write SQL of your own

1. Answer the two questions in the chapter.
2. Write `pricebook.sql`, and run `python -m pytest -q tests/pricebook.py` until it passes. Before the file exists, all nine tests fail.

The answers are in `answers/`. Look after you have tried.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | `~/naija-markets` from Part 2: the package, the two days in `work`, and `sql/rates.sql` from Lab 11 |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 24 trades, 13 rates for each day that you have in `work`, and `41 passed` |
| **May differ** | The days, and so the number of rates: 13 with one day, 26 with two, and 39 with three |
| **If it goes wrong** | Delete `work/markets.duckdb`, and type the long line again. It is made from files, so nothing is lost. The README has a table of messages |
| **If you skipped Lab 11** | Nothing is lost. `project/saved` in the lab has the file `rates.sql` that Lab 11 makes, and two days of rates. The block below shows how to put them in their places |

You need the project as Chapter 11 left it, with at least one real day in `work/`. If you skipped Chapter 11 because of Docker, or the Central Bank did not answer in Chapter 10, that is all right. The lab has both things saved, and the block below shows where they come in.

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch12
cd ~/naija-markets
source .venv/bin/activate
git switch -c tables
mkdir -p sql raw/brokerage work
```

Look what you have, with `ls sql work`. **Only if `sql/rates.sql` is missing**, or there is no file in `work` whose name begins with `cbn_2`, copy the saved ones:

```
cp $LAB/project/saved/rates.sql sql/
cp $LAB/project/saved/cbn_2026-12-2*.csv work/
```

Everybody goes on here:

```
cp $LAB/clients.sql $LAB/trades.sql $LAB/project/load.sql sql/
cp $LAB/project/test_tables.py tests/
cp $LAB/project/requirements-dev.txt .
python -m pip install -r requirements-dev.txt
cp $LAB/data/*.csv raw/brokerage/
cat sql/clients.sql sql/trades.sql sql/rates.sql sql/load.sql | duckdb work/markets.duckdb
```

You should have 24 trades. The rates are counted by day: 13 for each file in `work` whose name begins with `cbn_2`. So one day gives 13, two give 26, and three give 39. If the bank adds a currency or drops one, a day has another number. Then look at the file before you look for a mistake.

Change the first line if your lab files are somewhere else. Then run the tests, commit and merge, as the chapter shows.

`raw/` and `work/` are not in Git. The database is made from files, so you can always delete `work/markets.duckdb` and make it again with the last line.

## Second reading A: the same files in PostgreSQL

This needs Docker and Lab 11. If your project's database is running, take it down first with `docker compose down` in the project, because both want port 5432. That keeps its data. Then, from `labs/ch11`:

```
export POSTGRES_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_hex(16))')
docker compose down --volumes
docker compose up -d --wait db
```

The second line removes what Lab 11 left in *its own* practice database. The new password would not open the old one. Type what the chapter shows, and finish with `docker compose down --volumes`. The whole session is at the end of `tour_output.txt`.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `Table with name … already exists` | The database has been made already. Leave DuckDB with `.quit`, delete the lab's `.duckdb` file, and make it again |
| `Could not set lock on file`, or `being used by another process` | The database is open in another window. Type `.quit` there |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| `Conversion Error` or `Constraint Error` while your project loads | The message names the file or the table. Look at the file in `work` or `raw/brokerage`. Then `rm work/markets.duckdb`, and type the long line again |
| `No files found that match the pattern "work/cbn_2*.csv"` | You have fetched no day yet. Copy the two saved ones: `cp $LAB/project/saved/cbn_2026-12-2*.csv work/` |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete `brokerage.duckdb`, and the databases that you made for "Break it on purpose". Nothing else was changed on your computer.
