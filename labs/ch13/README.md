# Lab 13 — Nobody left out

You will watch a condition give three different answers, find two orders that a report lost, and build a report that cannot lose any. At the end, your project has the orders, and a count of its blanks.

Time: about 1 hour 30 minutes. You need Lab 12, which put DuckDB on your computer. There is nothing to download.

> **Synthetic data.** The clients, companies, trades and orders in `data/` are invented for teaching. The prices are not real NGX prices.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql` | Lab 12's three tables and the new one, `orders`, with the lines that fill them |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `break.sql` | The questions of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `roll_call.py`, `tests/` | The check that the parts add up, and its tests |
| `project/` | What Part C adds to your project |
| `data/` | The clients, companies and trades of Lab 12, and 14 orders |
| `load_postgres.sh` | Fills the practice database of Lab 11, for the second reading |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints. `labkit.sh` is the same file in every lab of Part 3 |
| `tour_output.txt` | Ada's Part C and the second reading in PostgreSQL, recorded on 27 December 2026 |

## What a blank means here

| Column | A blank means |
| --- | --- |
| `securities.sector` | Nobody has decided yet |
| `orders.limit_ngn` | Any price will do. This is an answer |
| `orders.channel` | Nobody wrote it down. This is a gap |
| `orders.note` | There was nothing to say |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch13` |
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

If you no longer have that environment, make a new one here, as the README of Lab 12 shows. The `requirements.txt` is the same.

**To begin again**, leave DuckDB with `.quit`, delete `brokerage.duckdb`, and type the `cat` line once more.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder and takes less than a minute on most computers. If `diff` prints nothing, every line is the same.

## Part B. Write SQL of your own

Answer the three questions in the chapter. Before each one, look at the table above and say what a blank would mean. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 12 left it, with everything committed on `main`. Ada's last commit there is called *Give the brokerage's records tables with rules*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The four lines with the blanks, and `44 passed` |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | `bash make_db.sh` makes the database new, as often as you like. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 12** | `labs/project/README.md` gives you the project as it stood at the end of Lab 12 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch13
cd ~/naija-markets
source .venv/bin/activate
git switch -c orders
cp $LAB/data/orders.csv raw/brokerage/
cp $LAB/project/orders.sql $LAB/project/load.sql sql/
cp $LAB/project/make_db.sh .
cp $LAB/project/test_orders.py tests/
mkdir -p checks
cp $LAB/project/blanks.sql checks/
bash make_db.sh
duckdb work/markets.duckdb < checks/blanks.sql
```

Change the first line if your lab files are somewhere else. Then run the tests, commit and merge, as the chapter shows. The new `load.sql` takes the place of the old one.

## Second reading B: where PostgreSQL puts the blanks

This needs Docker and Lab 11. From `labs/ch11`:

```
export POSTGRES_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_hex(16))')
docker compose down --volumes
docker compose up -d --wait db
bash ../ch13/load_postgres.sh
```

The second line removes what an earlier lab left in the practice database. Type what the chapter shows, and finish with `docker compose down --volumes`.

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
