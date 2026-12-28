# Lab 23 — Five documents, one sheet, and a report

Alpha Cement paid its shareholders ₦85 a share. A tool made ₦255 of it. You will find out how, turn five documents into three tables without losing anything unnoticed, read a sheet that was made for people, and check facts that somebody took out of a report.

Time: about 1 hour 15 minutes. You need Python and Lab 12. For Part C you need your project as Chapter 22 left it.

> **Synthetic data, and some that is real.** The companies, their documents, the price sheets, the annual report and the owners are invented for teaching. `data/inflation_2026.json` is real: three months from the Central Bank of Nigeria's list of inflation figures, as it stood on 26 December 2026, unchanged. The figures are worked out by the National Bureau of Statistics.

## What is here

| File | What it holds |
| --- | --- |
| `requirements.txt` | The libraries for the labs of Parts 4 and 5, which share one environment |
| `data/disclosures.json` | Five documents, one for each company |
| `flatten.py` | The tool that made ₦255 |
| `paths.py` | Lists every place in a set of documents, and what stands there. It works for any JSON file |
| `questions.sql`, `break.sql`, `answers.sql` | The SQL of the chapter, step by step |
| `tables.sql`, `load.sql` | One table for the companies, and one for each list |
| `data/prices_sheet.csv`, `read_sheet.py` | The sheet, and the program that reads it. `prices_sheet_april.csv` is the next month |
| `data/annual_report.txt`, `data/facts.csv`, `check_facts.py` | The report, five facts out of it, and the check |
| `round_trip.py` | Builds the documents again from the tables, and compares |
| `tests/` | The checks of section 23.9 |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | Python 3.11 or later, and about 50 MB of data for the download |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch23` |
| **Environment** | This lab's own. You make it below |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

Part 4 has an environment of its own. You make it here, and Labs 24 and 25 use it too:

```
cd labs/ch23
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**In Git Bash on Windows**, write `python -m venv .venv` and `source .venv/Scripts/activate`.

**To begin again**, leave DuckDB with `.quit`, delete `companies.duckdb`, and make it once more:

```
cat tables.sql load.sql | duckdb companies.duckdb
```

Steps 1 to 8 read the documents themselves, so they work in any DuckDB that you start in this folder. Step 13 makes two tables, and a table can be made only once under the same name.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Write SQL of your own

Answer the three questions in the chapter. They use the tables `company`, `director` and `dividend`. The answers are in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 22 left it, with everything committed on `main`, and the internet once. Ada's last commit there is called *Check the answer of every report*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | `figures` and `expected` are the same number, no figure is missing, and `102 passed` |
| **May differ** | The number of months, because a new one comes about the middle of each month. The Bureau also works out old months again, so a figure may have changed |
| **If it goes wrong** | If the bank does not answer, wait an hour. If it still does not, the lab has a saved list of 47 months. The README shows how to use it |
| **If you skipped Lab 22** | `labs/project/README.md` gives you the project as it stood at the end of Lab 22 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch23
cd ~/naija-markets
source .venv/bin/activate
git switch -c inflation
cp $LAB/project/cbn_inflation.py src/
cp $LAB/project/{inflation,load_inflation}.sql sql/
cp $LAB/project/figures_missing.sql checks/
cp $LAB/project/make_db.sh .
cp $LAB/project/tables.md docs/
cat $LAB/project/sheet_e.md >> docs/source-inventory.md
cp $LAB/project/{test_inflation,test_design_page}.py tests/
python src/cbn_inflation.py
python $LAB/paths.py raw/cbn_inflation.json
bash make_db.sh
```

Then ask it the questions in the chapter, run the tests, commit and merge.

- **How many figures must there be?** Your months times 8. The chapter shows the question, and `checks/figures_missing.sql` names any that is not there.
- **Your list has more months than the book's.** A new one comes about the middle of each month. The figures of old months may have changed too. Then the National Bureau of Statistics has worked them out again.
- **If you have added tables of your own**, do not copy `tables.md` over your page. Add the two lines about `inflation` and `inflation_series` to it.
- **If the bank's page does not answer**, wait an hour, and try once more. Do not ask again and again. The lab has a saved list with 47 months: `cp $LAB/project/saved/cbn_inflation.json raw/`. `project/saved/README.md` says what is in it.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `Table with name … already exists` | The database has been made already. Leave DuckDB with `.quit`, delete the lab's `.duckdb` file, and make it again |
| `Could not set lock on file`, or `being used by another process` | The database is open in another window. Type `.quit` there |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| `ERROR: gave up after …` from `cbn_inflation.py` | The bank did not answer. Wait an hour, or use the saved list: `cp $LAB/project/saved/cbn_inflation.json raw/` |
| `NOT NULL constraint failed: inflation."basket"` | The list has a heading that nobody has explained yet. Look at it with `paths.py`, find out what it means, and add a line to `inflation_series` in `sql/inflation.sql` |
| `NOT NULL constraint failed: inflation."percent"` | A month has no figure under a heading that you know. Look which one it is, and ask the publisher's page before you decide what the blank means |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete `companies.duckdb` and `prices.csv`. Keep `.venv`. The next two labs need it.
