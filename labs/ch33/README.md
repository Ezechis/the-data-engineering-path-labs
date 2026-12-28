# Lab 33 — Other modelling schools

The same year, in four models: the firm's own tables, the star, one wide table, and a vault. You ask all four the same questions, change something in each, and count what it costs. Then you choose.

Time: about 1 hour. You need the environment of Lab 23. For Part C you need your project as Chapter 32 left it.

> **Synthetic data.** The clients, trades, branches and notes are invented, and they are those of Labs 30 to 32. The smaller firm's five clients are those of Chapter 19. The public holidays of 2026 are real.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql`, `data/` | The tables of Lab 32, the smaller firm's clients, and a table of numbers that belong to the same person |
| `history.py`, `materialize.py`, `star/` | The star of Lab 32 |
| `wide/wide_trades.sql` | One wide table, made from the star |
| `vault/` | A small vault: hubs, a link and satellites |
| `questions/` | Four questions, and for each one a query for each model that can answer it |
| `compare.py` | Asks all of them, and says how many tables each answer needs |
| `change.py` | Changes something in each model, counts the rows, and takes it back |
| `schools.sql` | The chapter's other questions, with the two firms |
| `break.sql` | Breaking it on purpose |
| `vault.py`, `vault.sql` | For the second reading: loading a vault, list by list |
| `tests/` | Do the models agree? Does the vault forget anything? |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two tables, one with a fault |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch33` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch33
source ../ch23/.venv/bin/activate
cat tables.sql load.sql | duckdb year.duckdb
python history.py
python materialize.py wide/wide_trades.sql vault/*.sql
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

If `year.duckdb` is there already, delete it first with `rm year.duckdb`. Everything in it comes from the folder `data`.

## Part A. Prove that your computer agrees with the book

Leave DuckDB first, if it is open. The script makes the databases new.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes about a minute.

## Part B. Questions of your own

Answer the three questions in the chapter. The worked answers stand there too.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 32 left it, with everything committed on `main`. Ada's last commit there is called *Keep what was true of a client, and since when*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 300 rows in `wide_trades`, the first months of Lagos, and `183 passed` |
| **May differ** | The sizes in bytes, and the rows and bytes of `rates.parquet`, because your list of rates is another one than Ada's |
| **If it goes wrong** | If you have typed the line with `echo` twice, `star/order.txt` names the table twice. Take one of them out. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 32** | `labs/project/README.md` gives you the project as it stood at the end of Lab 32 |

Go to your project, switch its environment on, make a branch, and add the wide table to the star.

```
LAB=~/the-data-engineering-path-labs/labs/ch33
cd ~/naija-markets
source .venv/bin/activate
git switch -c which-model
cp $LAB/wide/wide_trades.sql star/
echo wide_trades >> star/order.txt
cp $LAB/project/share.py src/
cp $LAB/project/{which-model,layout,tables}.md docs/
cp $LAB/project/test_share.py tests/
bash make_db.sh | tail -n 3
python src/share.py
```

The branches get a file with a row for each branch and month, and no client in it. Read `docs/which-model.md`, and answer its five questions for yourself. Then run the tests, commit and merge:

```
python src/check_answers.py wide_trades trade_id
python -m pytest -q
git add src star docs tests
git commit -m "Say which model we chose and why, and share the months of the branches"
git switch main
git merge which-model
git branch -d which-model
```

## Your own piece

The chapter says what it should do. Write your table in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/my_wide.sql
python $LAB/yours.py mine/my_wide.sql
```

The program makes your table, compares it with the star trade by trade, and takes it back at the end.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. Then it asks `year.duckdb`. If you are stuck, `sample/for_the_branches.sql` is one that passes.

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

`rm -f year.duckdb vault.duckdb my_output.txt`
