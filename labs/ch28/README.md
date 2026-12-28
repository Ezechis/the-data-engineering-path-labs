# Lab 28 — A report that reads only what it needs

You will lay the same table down in many ways, and count each time what a question has to read. The answers stay the same, and a test makes sure of that. In Part C your project gets a folder that you may give to somebody else.

Time: about 1 hour. You need the environment of Lab 23, and nothing new. For Part C you need your project as Chapter 27 left it.

> **Synthetic data.** The trades, the clients, the brokers and the remarks are made up by a formula, in `make_trades.py`.

## What is here

| File | What it holds |
| --- | --- |
| `make_trades.py` | 200,000 trades on the 63 working days from January to March 2026, the same ones every time |
| `two_ways.py` | The same rows, laid down by rows and by columns, and what a report reads from each |
| `pack.py`, `bits.py` | Four ways to write a column down in less space |
| `columns.sql` | What DuckDB and Parquet do with the same columns |
| `handful.py` | One row at a time, all at once, or a handful |
| `split.sql` | The remarks get a file of their own |
| `folders.sql` | A folder for each month |
| `layouts.py` | Five layouts, four questions, and what each has to open |
| `small.sql`, `compact.py` | 315 small files, and how they become three |
| `break_it.py` | An order that you asked for, and did not get |
| `wide_postgres.sql` | For the second reading: the same rows in PostgreSQL |
| `tests/` | No layout changes an answer |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch28` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch28
source ../ch23/.venv/bin/activate
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes about two minutes, and about 40 megabytes on your disk.

`python handful.py --time` measures how long each way takes. The numbers are different on every computer, so they are not in `expected_output.txt`.

## Part B. Questions of your own

Answer the three questions in the chapter. For the first one, `python layouts.py --weighed` prints the table.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 27 left it, with everything committed on `main`. Ada's last commit there is called *Keep the old one until the new one is complete*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The same count and the same rate for 22 December 2026 on both sides, and `150 passed` |
| **May differ** | All the sizes, because your list has other rates in it than Ada's. Even with the same list, the folders for each year come out a little larger or smaller each time. If your list ends before that day, take another one |
| **If it goes wrong** | You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 27** | `labs/project/README.md` gives you the project as it stood at the end of Lab 27 |

Go to your project, switch its environment on, make a branch, and bring in the new files.

```
LAB=~/the-data-engineering-path-labs/labs/ch28
cd ~/naija-markets
source .venv/bin/activate
git switch -c share
cp $LAB/project/share.py src/
cp $LAB/project/test_share.py tests/
python src/share.py measure
python src/share.py
```

Your numbers will not be the book's, because your rates come from another day. Read them, and decide for yourself which order is best. If it is another one than Ada's, change `TABLES` in `src/share.py`.

Then be the branch in Kano. Take the file to an empty folder, and use nothing else:

```
mkdir ~/kano
cp share/rates.parquet ~/kano/
cd ~/kano
duckdb -c "SELECT count(*) AS rates, count(DISTINCT currency) AS currencies, min(rate_date) AS first, max(rate_date) AS last FROM 'rates.parquet'"
cd ~/naija-markets
duckdb work/markets.duckdb -c "SELECT count(*) AS rates, count(DISTINCT currency) AS currencies, min(rate_date) AS first, max(rate_date) AS last FROM rate_once"
rm -r ~/kano
```

The two answers must be the same. In the book they are 62,840 rates and 15 currencies. Compare one rate as well, for a day that your list has.

Then copy the page, with `cp $LAB/project/layout.md docs/`, and put *your* numbers in it. Add a line about `share/` to your `README.md`. Run the tests, commit and merge.

The files in `share/` are made from your database, so they do not go into the repository. Your `.gitignore` leaves out every `*.parquet` already.

**The second reading** needs Docker and the database of Lab 11. `wide_postgres.sql` makes the two tables.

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

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete the folder `work` in *this* lab.
