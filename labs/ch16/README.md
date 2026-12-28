# Lab 16 — Each rate once, and a day beside its neighbours

Two people work out "the five-day average" for the same day and get two numbers. You will find out why, learn to build a question in steps, and compare a row with its neighbours. You also meet two real rates that cannot both be true.

Time: about 2 hours. You need Lab 12, which put DuckDB on your computer, and Labs 14 and 15 for your project.

> **Synthetic data, and some that is real.** The clients, companies, trades, orders, addresses and January's rates in `data/` are invented for teaching. `data/published.csv` is real: 25 rates from the list of the Central Bank of Nigeria, as it stood on 26 December 2026, unchanged.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql` | The six tables of Labs 14 and 15, and the lines that fill them |
| `published.sql` | A seventh: the 25 real rates, repeats included |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `break.sql` | The questions of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `five.py`, `tests/` | The moving average worked out by hand, and the tests |
| `project/` | What Part C adds to your project |
| `data/` | The files that fill the tables |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch16` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

Switch on the environment of Lab 12, and make the database:

```
source ../ch12/.venv/bin/activate
cat tables.sql load.sql published.sql | duckdb brokerage.duckdb
duckdb brokerage.duckdb
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

**To begin again**, leave DuckDB with `.quit`, delete `brokerage.duckdb`, and type the `cat` line once more. You will need that if you run Step 9 or Step 19 twice, because a view can be made only once under the same name.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Write SQL of your own

Answer the three questions in the chapter. Write the steps in words first. Question 3 uses the view `days_in_dollars` from Step 9. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 15 left it, with everything committed on `main`. Ada's last commit there is called *Answer the question: each day's trades in dollars*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The two reports on January, and `49 passed` |
| **May differ** | 63,034 and 62,840, and the list of rates that disagree. A newer list has more of all of them, and the saved list of Lab 14 has far fewer |
| **If it goes wrong** | `bash make_db.sh` makes the database new. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 15** | `labs/project/README.md` gives you the project as it stood at the end of Lab 15 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch16
cd ~/naija-markets
source .venv/bin/activate
git switch -c compare
cp $LAB/project/{published,history,views}.sql sql/
cp $LAB/project/make_db.sh .
cp $LAB/project/rates_that_disagree.sql checks/
cp $LAB/project/{dollar_five,days_compared}.sql reports/
cp $LAB/project/test_views.py tests/
bash make_db.sh
duckdb work/markets.duckdb < checks/rates_that_disagree.sql
duckdb work/markets.duckdb < reports/dollar_five.sql
duckdb work/markets.duckdb < reports/days_compared.sql
```

Then run the tests, commit and merge, as the chapter shows.

- **`history.sql` and `make_db.sh`** take the place of the files of the same name from Lab 14.
- **Your numbers of rates** will be a little larger than the book's 63,034 and 62,840, if you fetched the list later. With the saved list of Lab 14 they are far smaller. The reports on January are the same with all of them.
- **`{a,b}.sql`** is short for `a.sql b.sql`. The shell writes it out before it copies.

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
