# Lab 31 — Facts and dimensions

"Our clients hold ₦531 million with us." They hold ₦52.8 million. You will find out what went wrong, build a star out of the firm's tables, and make a program that refuses a table which is not what it says it is.

Time: about 1 hour and 15 minutes. You need the environment of Lab 23. For Part C you need your project as Chapter 30 left it.

> **Synthetic data.** The clients, trades, prices, branches, notes and visits are invented, and they are those of Lab 30. The public holidays of 2026 are real, as the Federal Government declared them.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql`, `data/` | The tables of Lab 30, and what clients held when the year began, the price at the end of each month, and the public holidays |
| `star/` | The star: one file for each table, and `order.txt`. The first lines of each file say what is expected of its table |
| `materialize.py` | **Card 8, the Dataset Materializer.** Makes all the tables, looks at each one, and takes everything back if one is not right |
| `star.sql` | The chapter's questions to the star |
| `one_row.py` | The counting program of Lab 30 |
| `more/`, `second.sql` | For the second reading: a row that is filled in step by step, a visitors' book, and a snowflake |
| `answers.sql` | One way to answer the questions |
| `tests/` | Is each table what it says? Does a careless one stay outside? |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two tables, one with a fault |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch31` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch31
source ../ch23/.venv/bin/activate
cat tables.sql load.sql | duckdb year.duckdb
python materialize.py
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

If `year.duckdb` is there already, delete it first with `rm year.duckdb`. Everything in it comes from the folder `data`.

## Part A. Prove that your computer agrees with the book

Leave DuckDB first, if it is open. The script makes the database new.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes one to two minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. One way to answer them is in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 30 left it, with everything committed on `main`. Ada's last commit there is called *The year's trades, and a report in which one row is one trade*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The six tables and their rows, no row in `star_and_report_agree`, the refusal that you cause on purpose, and `175 passed` |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | If a table is `REFUSED`, the lines under it say why, and the old database is still there. `git restore star` takes back the mistake that you make on purpose. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 30** | `labs/project/README.md` gives you the project as it stood at the end of Lab 30 |

Go to your project, switch its environment on, make a branch, and let three more lists in.

```
LAB=~/the-data-engineering-path-labs/labs/ch31
cd ~/naija-markets
source .venv/bin/activate
git switch -c star
python src/land.py keep public_holidays 2026-12-24 $LAB/data/public_holidays.csv
python src/land.py keep opening_holdings 2026-01-02 $LAB/data/opening_holdings.csv
python src/land.py keep month_ends 2026-12-24 $LAB/data/month_ends.csv
```

Then the star, the program that makes it, two reports, and a check:

```
cp $LAB/project/agreements/*.json agreements/
cp $LAB/project/{holdings,load}.sql sql/
mkdir star
cp $LAB/star/* star/
cp $LAB/materialize.py $LAB/project/check_answers.py src/
cp $LAB/project/{months_by_branch,holdings_by_month}.sql reports/
cp $LAB/project/star_and_report_agree.sql checks/
cp $LAB/project/tables.md docs/
cp $LAB/project/test_{questions,design_page,home,star}.py tests/
cp $LAB/project/make_db.sh .
bash make_db.sh | tail -n 7
```

The star must say the same as the report of Lab 30, trade by trade. No rows is good:

```
duckdb work/markets.duckdb < checks/star_and_report_agree.sql
```

Now make the careless join on purpose, and see that nothing happens to the database that people ask:

```
git add star
sed -i 's/LEFT JOIN last_note AS n/LEFT JOIN contract_notes AS n/' star/fact_trades.sql
bash make_db.sh 2>&1 | tail -n 4
git restore star
bash make_db.sh | tail -n 1
```

Run the tests, commit and merge:

```
python -m pytest -q
git add raw agreements src sql star reports checks docs tests make_db.sh
git commit -m "A star that is made from the tables, and looked at before it is used"
git switch main
git merge star
git branch -d star
```

If Git says that `star` could be a folder or a branch, write `git merge refs/heads/star`.

## Your own piece

The chapter says what it should do. Write your table in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/my_table.sql
python $LAB/yours.py mine/my_table.sql
```

The program makes your table, spoils it in three ways, and looks whether the lines at its top notice. It takes everything back at the end.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. Then it asks `year.duckdb`. If you are stuck, `sample/client_months.sql` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Table with name … already exists` | The database has been made already. Leave DuckDB with `.quit`, delete the lab's `.duckdb` file, and make it again |
| `Could not set lock on file`, or `being used by another process` | The database is open in another window. Type `.quit` there |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| `year.duckdb` is in a state that you do not understand | `rm year.duckdb`, and then `cat tables.sql load.sql \| duckdb year.duckdb`. Everything in it comes from the folder `data` |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`rm -f year.duckdb my_output.txt`
