# Lab 17 — One clock, and one name for each thing

One table, 14 orders, and three answers to "how many came in January?" You will find out where a month ends, whose midnight counts, and what can hide behind the last letter of a word.

Time: about 1 hour 30 minutes. You need Lab 12, which put DuckDB on your computer, and Labs 14 to 16 for your project.

> **Synthetic data, and some that is real.** The clients, companies, trades, orders, January's rates and `data/old_sheet.csv` are invented for teaching. `data/old_rates.csv` is real: 27 rates from the list of the Central Bank of Nigeria, as it stood on 26 December 2026, unchanged. That includes the names with a space or a tab behind them, and the numbers that cannot be right.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql` | The six tables of the labs before this one, and the lines that fill them |
| `more_tables.sql` | Two more: the old rates, and the sheet from a branch |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `break.sql` | The questions of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `tests/` | The edges of a day and of a month, and text that must not turn into a wrong value |
| `project/` | What Part C adds to your project |
| `load_postgres.sh` | Puts the tables into the PostgreSQL of Lab 11, if you want them there |
| `data/` | The files that fill the tables |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C and the second reading, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch17` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

Switch on the environment of Lab 12, and make the database:

```
source ../ch12/.venv/bin/activate
cat tables.sql load.sql more_tables.sql | duckdb brokerage.duckdb
duckdb brokerage.duckdb
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

**To begin again**, leave DuckDB with `.quit`, delete `brokerage.duckdb`, and type the `cat` line once more. Steps 17 and 21 make a view, and a view can be made only once under the same name.

**Do not open `old_rates.csv` in a spreadsheet and save it.** The spaces and tabs are the point of it, and some programs take them off without telling you.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Write SQL of your own

Answer the three questions in the chapter. Question 1 uses the view `orders_lagos` from Step 21. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 16 left it, with everything committed on `main`. Ada's last commit there is called *Keep each rate once, and compare a day with the five before it*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The three weeks, and `53 passed` |
| **May differ** | The number of rates for each currency, and the list of odd rates, if your list is newer than Ada's |
| **If it goes wrong** | `bash make_db.sh` makes the database new. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 16** | `labs/project/README.md` gives you the project as it stood at the end of Lab 16 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch17
cd ~/naija-markets
source .venv/bin/activate
git switch -c tidy
cp $LAB/project/{orders,published,views}.sql sql/
cp $LAB/project/odd_rates.sql checks/
cp $LAB/project/dollars_by_week.sql reports/
cp $LAB/project/test_time_and_names.py tests/
bash make_db.sh
duckdb work/markets.duckdb < checks/odd_rates.sql
duckdb work/markets.duckdb < reports/dollars_by_week.sql
```

Then run the tests, commit and merge, as the chapter shows.

- **The three files for `sql/`** take the place of the ones with the same name. Each has something new at the end or in the middle, and the rest is as it was.
- **Your list may have a few more lines than the book's**, if you fetched it later.

## The second reading in PostgreSQL

It needs Docker and Lab 11. The commands are in the chapter. Nothing has to be loaded for them.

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
