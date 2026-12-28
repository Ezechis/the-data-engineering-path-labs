# Lab 20 — Two million rows, and two tellers

You will ask DuckDB how it finds an answer, give it an index, and see when the index is no help. Then two tellers pay money out of one account at the same moment, and you lose a payment. And then you don't.

Time: about 1 hour 30 minutes. You need Lab 12, which put DuckDB on your computer, and Labs 14 to 19 for your project. The database needs about 200 megabytes of disk.

> **Synthetic data.** All two million trades and 50,000 clients are worked out from a counter in `big.sql`. Nobody in them exists. Everybody who runs the file gets the same ones.

## What is here

| File | What it holds |
| --- | --- |
| `big.sql` | Makes the clients and the trades |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `three_ways.py` | A hundred questions, or one |
| `two_tellers.py` | Four ways to pay out money. The first one loses some |
| `break.sql`, `two_programs.py` | The experiments of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `hide_times.py` | Takes the times out of a plan, so that yours can be compared with the book's |
| `big_postgres.sql`, `two_tellers_postgres.py`, `windows.py` | For the second reading |
| `tests/` | The index changes the way and not the answer, and three of the four ways lose nothing |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, and both second readings, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch20` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

This lab has a database of its own, `big.duckdb`.

```
source ../ch12/.venv/bin/activate
duckdb big.duckdb < big.sql
duckdb big.duckdb
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

Leave DuckDB with `.quit` before you start one of the Python files. Only one program at a time may have the database open.

**To begin again**, leave DuckDB, delete `big.duckdb`, and make it again with the second line.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder, and takes about a minute. If `diff` prints nothing, every line is the same. The times are not compared, because they are different on each computer. To see yours, type the questions at DuckDB's prompt, and run `python three_ways.py`.

## Part B. Three questions of your own

They are in the chapter. Guess the plans before you look at them. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 19 left it, with everything committed on `main`. Ada's last commit there is called *Say why each table is there, and what a client number looks like*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The names of the reports, how many rows each has, and `71 passed` |
| **May differ** | Every number of seconds, and which report is the slowest |
| **If it goes wrong** | To take the index away again, `bash make_db.sh`. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 19** | `labs/project/README.md` gives you the project as it stood at the end of Lab 19 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch20
cd ~/naija-markets
source .venv/bin/activate
git switch -c speed
cp $LAB/project/how_long.py src/
cp $LAB/project/test_how_long.py tests/
cp $LAB/project/speed.md docs/
python src/how_long.py
```

Run the last line three times. Do you get the same numbers? Then make the index, measure, make the database again, and measure once more, as the chapter shows.

**`docs/speed.md` is Ada's decision, with Ada's date.** Write your own date and your own numbers. If you decide in another way, write down why.

## Second readings

For both you need Docker and Lab 11. From the folder `labs/ch11`, with its practice database started:

```
bash sql.sh -q < ../ch20/big_postgres.sql
python3 ../ch20/two_tellers_postgres.py
```

Your times and plans will be a little different from the book's. PostgreSQL decides how many workers it uses by looking at your computer.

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
| `No space left on device` | The chapter's file needs 200 MB. Delete `big.duckdb` in the lab's folder, make room, and make it again |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete `big.duckdb`. In `labs/ch11`, `docker compose down --volumes` removes the practice database.
