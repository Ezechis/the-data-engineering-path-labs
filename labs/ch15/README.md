# Lab 15 — The answer, day by day

Two people work out the average price of the same seven purchases, and get two different numbers. You will find out why, learn to make one line for each group, and give each day's trades in dollars with a column that says what is missing.

Time: about 1 hour 30 minutes. You need Lab 12, which put DuckDB on your computer, and Lab 14 for your project.

> **Synthetic data.** The clients, companies, trades, orders, addresses and rates in `data/` are invented for teaching. There is no rate for 20 January 2026, on purpose.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql` | The six tables of Lab 14, and the lines that fill them |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `break.sql` | The questions of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `parts.py`, `tests/` | The check that the parts make the whole, and its tests |
| `every_trade.py` | Says whether each trade is in a report once, and only once |
| `load_postgres.sh` | Puts the same tables into the PostgreSQL of Lab 11 (second reading) |
| `project/` | What Part C adds to your project |
| `data/` | The files that fill the tables |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C and the second reading, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch15` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

Switch on the environment of Lab 12, and make the database:

```
source ../ch12/.venv/bin/activate
cat tables.sql load.sql | duckdb brokerage.duckdb
duckdb brokerage.duckdb
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

**To begin again**, leave DuckDB with `.quit`, delete `brokerage.duckdb`, and type the `cat` line once more.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Write SQL of your own

Answer the three questions in the chapter. For each one, say first what one row of the answer will be. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 14 left it, with everything committed on `main`. Ada's last commit there is called *Put every trade beside the dollar rate of its day*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 14 days, their totals in naira, a 0 at the end of each line, and `47 passed` |
| **May differ** | The dollars, but only if the bank has corrected a rate of January 2026 |
| **If it goes wrong** | The report only reads, so run it as often as you like. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 14** | `labs/project/README.md` gives you the project as it stood at the end of Lab 14 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch15
cd ~/naija-markets
source .venv/bin/activate
git switch -c by-day
cp $LAB/project/dollars_by_day.sql reports/
cp $LAB/project/test_dollars.py tests/
duckdb work/markets.duckdb < reports/dollars_by_day.sql
```

Then run the tests, commit and merge, as the chapter shows.

`test_dollars.py` takes the place of the file of the same name from Lab 14, and covers both reports.

## Second reading B. PostgreSQL

With Docker running, and `POSTGRES_PASSWORD` set as in Lab 11, from the folder `labs/ch11`:

```
docker compose up -d --wait db
bash ../ch15/load_postgres.sh
bash sql.sh -c "SELECT avg(price_ngn) FROM trades WHERE symbol = 'DELTAFOODS' AND side = 'BUY'"
docker compose down --volumes
```

You should see 12.70, with more zeros behind it. It is the average of the purchases of Delta Foods, as in the chapter. The last line removes the tables again.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `../ch12/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 12. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Table with name … already exists` | The database has been made already. Leave DuckDB with `.quit`, delete the lab's `.duckdb` file, and make it again |
| `Could not set lock on file`, or `being used by another process` | The database is open in another window. Type `.quit` there |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete `brokerage.duckdb`. Nothing else was changed on your computer.
