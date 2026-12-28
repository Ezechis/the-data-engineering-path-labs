# Lab 30 — From questions to models

One question from the head of trading has three right answers. You will find all three, decide what the question means, choose what one row is, and build the table that answers it. Then you count its rows, and find that the first try is wrong.

Time: about 1 hour. You need the environment of Lab 23. For Part C you need your project as Chapter 29 left it.

> **Synthetic data.** The clients, the trades, the branches and the notes are invented. All four labs of Part 6 use the same year, 2026. The dollar rates in `data/rates.csv` are real, from the Central Bank of Nigeria, fetched on 26 December 2026.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql`, `data/` | The firm's own tables, and one invented year: 300 trades, 12 clients, 4 branches and the app |
| `three.sql` | The three answers |
| `words.sql` | What "branch" and "Kola Bello" can mean |
| `grain.sql` | Three tables that could be made, and what each can still answer |
| `question.md` | The question, decided. One page |
| `first_try.sql`, `trade_report.sql` | The table that answers it: a first try, and a better one |
| `one_row.py` | Counts whether one row is really one of what you say it is |
| `look.sql` | The answer, and the checks |
| `break.sql`, `answers.sql` | Breaking it on purpose, and one way to answer the three questions |
| `crow.sql`, `bill.sql` | For the second reading |
| `tests/` | One row is one trade, nothing is lost, and the money agrees |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two sheets, one with a fault |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch30` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch30
source ../ch23/.venv/bin/activate
cat tables.sql load.sql | duckdb year.duckdb
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

If `year.duckdb` is there already, delete it first with `rm year.duckdb`. Everything in it comes from the folder `data`.

## Part A. Prove that your computer agrees with the book

Leave DuckDB first, if it is open. The script makes the database new.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes about a minute.

## Part B. Questions of your own

Answer the three questions in the chapter. One way to answer them is in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 29 left it, with everything committed on `main`. Ada's last commit there is called *Say where everything lives, and that the second copy was tried*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 300 trades, the five lines of the last report, and `163 passed` |
| **May differ** | The number of files in `raw/`, and the number of rates, because you have fetched other days than Ada. With the saved list of rates, the dollars stay blank from February on |
| **If it goes wrong** | `bash make_db.sh` makes the database new. If it refuses, the old one is still there. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 29** | `labs/project/README.md` gives you the project as it stood at the end of Lab 29 |

Go to your project, switch its environment on, make a branch, and let the year in. Each file gets the day that it is about.

```
LAB=~/the-data-engineering-path-labs/labs/ch30
cd ~/naija-markets
source .venv/bin/activate
git switch -c questions
python src/land.py keep trades 2026-12-24 $LAB/data/trades.csv
python src/land.py keep clients 2026-10-01 $LAB/data/clients.csv
python src/land.py keep branches 2026-12-24 $LAB/data/branches.csv
python src/land.py keep trade_branch 2026-12-24 $LAB/data/trade_branch.csv
python src/land.py keep contract_notes 2026-12-24 $LAB/data/contract_notes.csv
python src/land.py newest trades --each-day
```

The last line shows both lists of trades: the old one stays in `raw/`, beside the new one. Then bring in what is needed for the three new tables and the report:

```
cp $LAB/project/agreements/*.json agreements/
cp $LAB/project/{branches,load,history}.sql sql/
cp $LAB/project/commission_by_branch.sql reports/
cp $LAB/project/make_db.sh .
cp $LAB/project/check_answers.py src/
cp $LAB/project/{questions,tables}.md docs/
cp $LAB/project/test_{questions,design_page}.py tests/
bash make_db.sh
```

If you have changed one of these files yourself, compare before you copy: `git diff --no-index src/check_answers.py $LAB/project/check_answers.py`.

Is one row one trade, and does every report still pass?

```
python src/check_answers.py trade_report trade_id
python src/check_answers.py
duckdb work/markets.duckdb < reports/commission_by_branch.sql
```

Read `docs/questions.md`, and put it into your own words. Then run the tests, commit and merge:

```
python -m pytest -q
git add raw agreements src sql reports docs tests make_db.sh
git commit -m "The year's trades, and a report in which one row is one trade"
git switch main
git merge questions
git branch -d questions
```

## Your own piece

The chapter says what it should do. Write your sheet in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/my_question.md
python $LAB/yours.py mine/my_question.md
```

The program reads your sheet, asks your query in `work/markets.duckdb`, and says `NOT YET` with a reason, or that everything is decided. It changes nothing.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. Then it asks `year.duckdb`. If you are stuck, `sample/best_clients.md` is one that passes.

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
