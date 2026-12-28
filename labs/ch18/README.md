# Lab 18 — A load that can be run twice

You will move every client to Enugu by accident, take it back, sell shares, pull the plug in the middle of the sale, and load the same file twice. All of it is on a database that is made again in a second.

Time: about 1 hour 30 minutes. You need Lab 12, which put DuckDB on your computer, and Labs 14 to 17 for your project.

> **Synthetic data.** Everything in `data/` is invented for teaching: the clients, companies, trades, orders, accounts and rates. The "corrected" rate of 27 January was never published by anybody.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql` | The six tables of the labs before this one, and the lines that fill them |
| `more_tables.sql` | `holdings` and `cash`: who owns what, and what is in the accounts |
| `questions.sql` | Every change of the chapter, in order, step by step |
| `break.sql` | The changes of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `power_cut.py` | Stops a sale at four different moments, and shows what is left |
| `tests/` | Changes that belong together, and loads that can be run twice |
| `two_windows.py`, `windows.py` | The second reading: two people in the same PostgreSQL |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and one way to write it |
| `load_postgres.sh` | Puts the tables into the PostgreSQL of Lab 11, if you want them there |
| `data/` | The files that fill the tables, and two that arrive later |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C and the second reading, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch18` |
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

**To make the database new**, which this chapter asks for several times, leave DuckDB with `.quit` and type:

```
rm brokerage.duckdb
cat tables.sql load.sql more_tables.sql | duckdb brokerage.duckdb
```

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same. It takes about half a minute, most of it for the power cuts.

## Part B. Three changes of your own

They are in the chapter. Make the database new first, and use the four beats: look, begin and change, look again, commit. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 17 left it, with everything committed on `main`. Ada's last commit there is called *Tidy the names of currencies, and name each week by its Monday*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | No rows in the check, the same number of rates before and after, and `64 passed` |
| **May differ** | The number itself. It is 63,034 in the book. In the two refusals, the day and the currency may be others |
| **If it goes wrong** | `make_db.sh` still builds everything from nothing. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 17** | `labs/project/README.md` gives you the project as it stood at the end of Lab 17 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch18
cd ~/naija-markets
source .venv/bin/activate
git switch -c refresh
cp $LAB/project/history.sql sql/
cp $LAB/project/rates_that_changed.sql checks/
cp $LAB/project/refresh.sh .
cp $LAB/project/test_refresh.py tests/
duckdb work/markets.duckdb < checks/rates_that_changed.sql
bash refresh.sh
bash refresh.sh
```

Then run the tests, commit and merge, as the chapter shows.

The check has three words in its last column: *new*, *corrected* and *gone*. A rate that is gone was on your old list and is not on the new one. `refresh.sh` leaves it where it is, and you decide.

**When you want a newer list** (not needed today), delete `raw/cbn_history.json`, run `python src/cbn_history.py`, look at `checks/rates_that_changed.sql`, and then run `bash refresh.sh`. It is about 8 MB, so do it when you need it, and not every hour.

## Your own piece

The chapter says what it should do. Write it in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/orders_again.sql
python $LAB/yours.py mine/orders_again.sql
```

The program looks at it, and says `works`, or `NOT YET` with a hint. It touches nothing of yours. When it works, keep it:

```
git add mine
git commit -q -m "Write a load of my own that can be run twice"
```

**Without the project**, write the file anywhere, switch on the environment of Part A, and run `python yours.py` with the path of your file, from this folder. If you are stuck, `sample/orders_again.sql` is one way to write it.

## The second reading in PostgreSQL

Start the practice database of Lab 11, as its README says. Then, from `labs/ch11`:

```
python3 ../ch18/two_windows.py
docker compose down --volumes
```

You can also open two terminals and type both sides yourself. In each one, `bash sql.sh` will not do, because it closes after every statement. Use `docker compose exec db psql -U postgres -d naija`.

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
