# Lab 21 — One report, two languages

Two programs make the same report from the same 24 trades, and get two answers. You will find out why, see what happens when a visitor types SQL into a search box, and do ten tasks in both languages.

Time: about 1 hour 15 minutes. You need Lab 12, which put DuckDB on your computer, and Labs 14 to 20 for your project.

> **Synthetic data.** The brokerage, its clients, its trades, its exchange rates and the people in the newsletter are invented for teaching.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql`, `data/` | The brokerage's tables, as in the labs before this one |
| `by_hand.py`, `report.sql`, `in_sql.py` | One report, made twice |
| `first_steps.py` | Connect, ask and fetch |
| `search.py` | Glued text, a parameter, and four visitors |
| `values.py` | What each type becomes in Python |
| `carried.py` | How many rows have to be carried |
| `ten_tasks.py` | Ten tasks, both ways |
| `break_it.py` | The experiments of "Break it on purpose" |
| `answers/` | One way to do Part B |
| `same_in_postgres.py`, `in_pieces.py` | For the second reading |
| `tests/` | The report, the visitors, and the ten tasks |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, and second reading A, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch21` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
source ../ch12/.venv/bin/activate
cat tables.sql load.sql | duckdb brokerage.duckdb
python by_hand.py
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

**To begin again**, delete `brokerage.duckdb`, and make it again with the second line. No program in this lab changes it. The table that is lost in `search.py` is made in memory, each time anew.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Three questions of your own

They are in the chapter. For the first, copy `by_hand.py` and change the copy. The answers are in `answers/`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 20 left it, with everything committed on `main`. Ada's last commit there is called *Measure the reports, and write down why there is no index*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The page for January with its 14 days, the refusal, and `77 passed` |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | The page is made again each time. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 20** | `labs/project/README.md` gives you the project as it stood at the end of Lab 20 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch21
cd ~/naija-markets
source .venv/bin/activate
git switch -c month-report
cp $LAB/project/month_report.py src/
cp $LAB/project/test_month_report.py tests/
python src/month_report.py 2026-01
cat work/2026-01.md
```

Then run the tests, commit and merge, as the chapter shows. `work/` is not kept in Git, so the page itself is not committed. It can be made again at any time.

`refresh.sh` from Chapter 18 still works. It only loads.

## Second reading A

It needs Docker, Lab 11, and the driver for PostgreSQL:

```
python -m pip install "psycopg[binary]==3.3.6"
```

You also need the practice database of Lab 11, and its password in this window. So begin in its folder, with a new one:

```
cd ~/the-data-engineering-path-labs/labs/ch11
export POSTGRES_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_hex(16))')
docker compose down --volumes
docker compose up -d --wait db
python ../ch21/same_in_postgres.py
```

You should see 2, 2 and 0. The program makes a table called `newsletter`, so it runs once in each database. **To run it again**, type the last three lines again. The first of them throws away the *practice* database, and not your project's.

**If it says `connection refused`, or waits and says nothing**, press Ctrl+C. The program looks for the database at port 5432. If you gave Lab 11 another one in `compose.yaml`, name it here too, and let the program give up after eight seconds:

```
PGHOSTADDR=127.0.0.1 PGPORT=5433 PGCONNECT_TIMEOUT=8 python ../ch21/same_in_postgres.py
```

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
