# Lab 24 — Read it, or say why not

A dash that became a zero, a name that is two names, an hour that London has twice. You will read each of them on purpose, and then build a reader for price lists that never guesses.

Time: about 1 hour 15 minutes. You need Lab 23, which made the environment for this Part. For Part C you need your project as Chapter 23 left it.

> **Synthetic data, and some that is real.** The price lists, the partners and the names are invented for teaching. The prices in `project/price_lists` are invented too. The Nigerian Exchange does not allow programs to collect its prices without written consent, and the companies in this book do not exist. Two figures are real: the inflation of January 2025 as the Central Bank of Nigeria gave it on 20 February 2025, and as its list had it on 26 December 2026.

## What is here

| File | What it holds |
| --- | --- |
| `data/quiet_day.csv` | How much twelve shares changed on a day when only seven were traded |
| `books.py`, `data/partners_old.csv` | One file, and four code books |
| `which_bytes.py` | Which bytes three old code books refuse |
| `data/names.csv` | One name, written down four times |
| `amounts.py`, `dashes.py` | A reader for amounts, and the four short lines that look alike |
| `moments.py` | Turns a time on somebody's wall into a moment, or refuses |
| `read_prices.py` | Reads whole price lists: what is good, and what is refused, with the reason |
| `data/price_list_*.csv` | Three lists: one full of slips, the quiet day, and one that looks perfect |
| `tables.sql`, `load.sql` | The table `prices`, and the line that fills it from `read/prices.csv` |
| `questions.sql`, `break.sql`, `answers.sql` | The SQL of the chapter, step by step |
| `repair.py`, `data/garbled.txt` | The second reading: a text that was read with the wrong code book |
| `tests/` | What is read, what is refused, and that nothing gets lost |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch24` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch24
source ../ch23/.venv/bin/activate
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

Steps 1 to 11 and Step 15 work in any DuckDB that you start in this folder. Steps 12 to 14 need the table:

```
python read_prices.py read data/price_list_2026-03-16.csv data/price_list_2026-03-17.csv
cat tables.sql load.sql | duckdb prices.duckdb
duckdb prices.duckdb
```

**To begin again**, leave DuckDB with `.quit`, delete `prices.duckdb`, and type the `cat` line once more.

**Do not open the files in `data/` in a spreadsheet and save them.** The dashes, the marks and the letter O are the point of it.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Write SQL of your own

Answer the three questions in the chapter. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 23 left it, with everything committed on `main`. Ada's last commit there is called *Bring in the inflation figures, one row for each*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 118 lines accepted and 2 refused, the same two holes, and `116 passed` |
| **May differ** | The two months that look alike, if the list has been put right since |
| **If it goes wrong** | `bash make_db.sh` reads all the lists again. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 23** | `labs/project/README.md` gives you the project as it stood at the end of Lab 23 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch24
cd ~/naija-markets
source .venv/bin/activate
git switch -c prices
cp -r $LAB/project/price_lists raw/
cp $LAB/{amounts,read_prices}.py $LAB/project/check_answers.py src/
cp $LAB/project/{prices,load_prices}.sql sql/
cp $LAB/project/{months_alike,lists_that_do_not_join}.sql checks/
cp $LAB/project/trades_beside_close.sql reports/
cp $LAB/project/{tables,reading-rules}.md docs/
cat $LAB/project/sheet_f.md >> docs/source-inventory.md
cp $LAB/project/{test_prices,test_design_page,test_questions}.py tests/
cp $LAB/project/make_db.sh .
bash make_db.sh
```

Then look at what was refused, ask the questions in the chapter, run the tests, commit and merge.

- **`docs/reading-rules.md` is the most important file of this lab.** If you have a source of your own, add a line for it.
- **If you have added reports or tables of your own**, do not copy `check_answers.py` and `tables.md` over yours. Add the new lines to them.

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

Delete `prices.duckdb`, `partners.csv` and the folder `read`. Nothing else was changed on your computer.
