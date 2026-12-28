# Lab 14 — A month in dollars

You will find out why a list of 24 trades has 25 lines, and learn to say how many lines a join will give before you run it. At the end, your project puts every trade beside the real dollar rate of its day.

Time: about 2 hours. You need Lab 12, which put DuckDB on your computer. For your project you also need the internet, to fetch a list of about 8 MB once.

> **Synthetic data.** The clients, companies, trades, orders, addresses and rates in `data/` are invented for teaching. In `data/rates.csv`, the rate for 20 January 2026 is missing on purpose. The rates that you fetch in Part C are the real ones.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql` | Six tables, and the lines that fill them. Two are new: `client_emails` and `fx_rate` |
| `exchange.sql` | A seventh: the exchange's own list of the firm's trades |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `break.sql` | The questions of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `check_join.py`, `tests/` | The check of the lines and the money, and its tests |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and one way to write it |
| `data/` | The files that fill the tables |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, recorded on 27 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch14` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

Switch on the environment of Lab 12, and make the database:

```
source ../ch12/.venv/bin/activate
cat tables.sql load.sql exchange.sql | duckdb brokerage.duckdb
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

Answer the three questions in the chapter. For each one, write down first how many lines you expect. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 13 left it, with everything committed on `main`, and the internet once. Ada's last commit there is called *Keep the orders, and count the blanks*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 24 trades with no blanks among them, and `46 passed` |
| **May differ** | The number of days on the list and its size, because the bank adds a day every working day. A value in dollars changes only if the bank has corrected a rate of January 2026 |
| **If it goes wrong** | If the bank does not answer, wait an hour. If it still does not, the lab has a saved list of three months, which is enough for every report on January. The README shows how to use it |
| **If you skipped Lab 13** | `labs/project/README.md` gives you the project as it stood at the end of Lab 13 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch14
cd ~/naija-markets
source .venv/bin/activate
git switch -c dollars
cp $LAB/project/cbn_history.py src/
cp $LAB/project/history.sql sql/
cp $LAB/project/make_db.sh .
cp $LAB/project/days_without_rate.sql checks/
mkdir -p reports
cp $LAB/project/trades_in_dollars.sql reports/
cp $LAB/project/test_dollars.py tests/
python src/cbn_history.py
bash make_db.sh
duckdb work/markets.duckdb < checks/days_without_rate.sql
duckdb work/markets.duckdb < reports/trades_in_dollars.sql
```

Then run the tests, commit and merge, as the chapter shows.

- **The list is fetched once.** After that, `cbn_history.py` says that it is there. If you want a newer one, delete `raw/cbn_history.json`.
- **If the fetch gives up**, wait an hour and try once more. The bank's server sometimes takes long to begin.
- **If the bank does not answer, or has changed its page**, use the saved list: `cp $LAB/project/saved/cbn_history.json raw/`. It has three months, and every report on January works with it. `project/saved/README.md` says what is in it.

## Your own piece

The chapter says what it should do. Write it in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/who_bought_what.sql
python $LAB/yours.py mine/who_bought_what.sql
```

The program looks at it, and says `works`, or `NOT YET` with a hint. It touches nothing of yours. When it works, keep it:

```
git add mine
git commit -q -m "Write a report of my own"
```

**Without the project**, write the file anywhere, switch on the environment of Part A, and run `python yours.py` with the path of your file, from this folder. If you are stuck, `sample/who_bought_what.sql` is one way to write it.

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
| `ERROR: gave up after …` from `cbn_history.py` | The bank did not answer. Wait an hour, or use the saved list: `cp $LAB/project/saved/cbn_history.json raw/` |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete `brokerage.duckdb`. Nothing else was changed on your computer.
