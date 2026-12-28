# Lab 19 — From a sheet to tables

The brokerage has bought a small firm whose whole business is on one sheet. You will find its mistakes, decide which tables there should be, move everything over, and show that nothing was lost.

Time: about 1 hour 30 minutes. You need Lab 12, which put DuckDB on your computer, and Labs 14 to 18 for your project.

> **Synthetic data.** The small firm, its two brokers, its five clients, their addresses and all 18 trades in `data/sheet.csv` are invented for teaching. So are the mistakes. There are five of them.

## What is here

| File | What it holds |
| --- | --- |
| `sheet.sql` | Loads the sheet exactly as it came |
| `design.sql` | The five tables |
| `fill.sql` | What people decided, and then the way from the sheet to the tables |
| `questions.sql` | Every question of the chapter, in order, step by step |
| `break.sql` | The experiments of "Break it on purpose" |
| `answers.sql` | One way to do Part B |
| `tests/` | Nothing lost, nothing made up, and the rules hold |
| `project/` | What Part C adds to your project |
| `data/` | The sheet |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch19` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

This lab does not use the brokerage's tables. It has a database of its own, `firm.duckdb`.

```
source ../ch12/.venv/bin/activate
duckdb firm.duckdb < sheet.sql
duckdb firm.duckdb
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

In section 19.7 you add the design. Leave DuckDB with `.quit` first:

```
cat design.sql fill.sql | duckdb firm.duckdb
```

**To begin again**, leave DuckDB, delete `firm.duckdb`, and make it in one go:

```
cat sheet.sql design.sql fill.sql | duckdb firm.duckdb
```

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Three questions of your own

They are in the chapter. For questions 2 and 3, draw the tables on paper before you write any SQL. Say for each table what one row is, and what the key is. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 18 left it, with everything committed on `main`. Ada's last commit there is called *Load the list again without building everything again*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The refusal of client 4127, and `70 passed` |
| **May differ** | The reasons in `docs/tables.md`, once you have put them into your own words |
| **If it goes wrong** | If the test asks for the line of a table, write that line into `docs/tables.md`. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 18** | `labs/project/README.md` gives you the project as it stood at the end of Lab 18 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch19
cd ~/naija-markets
source .venv/bin/activate
git switch -c design
mkdir -p docs
cp $LAB/project/clients.sql sql/
cp $LAB/project/tables.md docs/
cp $LAB/project/test_design_page.py tests/
bash make_db.sh
duckdb work/markets.duckdb -c "INSERT INTO clients VALUES ('4127', 'Adaeze Obi', 'Lagos', 2)"
```

The last line must be refused. Then run the tests, commit and merge, as the chapter shows.

**`docs/tables.md` is Ada's page.** Read it, and then change the reasons to your own words. If you have added a table that the book does not have, the test will ask you for its line.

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

Delete `firm.duckdb`. Nothing else was changed on your computer.
