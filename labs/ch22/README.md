# Lab 22 — Nine questions, and all of them run

You find a report that somebody left behind, and learn how to tell whether it can be trusted. Then you put eight good-looking questions to a few nasty rows. None of the eight is right.

Time: about 1 hour 15 minutes. You need Lab 12, which put DuckDB on your computer, and Labs 14 to 21 for your project.

> **Synthetic data.** The brokerage, its clients, its trades and its exchange rates are invented for teaching.

## What is here

| File | What it holds |
| --- | --- |
| `tables.sql`, `load.sql`, `data/` | The brokerage's tables, as in the labs before this one |
| `inherited/` | The report that was left behind, as it was found |
| `lost_and_doubled.sql` | How often each trade is in that report: not at all, once, or twice |
| `laid_out.sql`, `side_by_side.py` | The same question, laid out, and the proof that it is the same |
| `clients_in_january.sql` | The same job, for somebody who was not there |
| `faults.py` | Four checks that fit nearly every answer |
| `eight/` | Eight questions, each with one mistake |
| `kind.sql`, `nasty.sql`, `review.py` | Two small sets of rows, and the answers worked out by hand |
| `to_review.sql` | A question that a colleague would like you to review |
| `answers/` | One way to do Part B |
| `spoil.py` | For the second reading: spoil a question that is right, and see whether the rows notice |
| `break.sql` | The experiments of "Break it on purpose" |
| `tests/` | The repaired questions on both sets of rows, and the four checks |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and one way to write it |
| `colleagues/` | Four files with the same first line. Three of them do not keep it |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | Ada's Part C, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 12. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch22` |
| **Environment** | `source ../ch12/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
source ../ch12/.venv/bin/activate
cat tables.sql load.sql | duckdb brokerage.duckdb
duckdb brokerage.duckdb < inherited/final_report_v3_USE_THIS.sql
```

**In Git Bash on Windows**, write `source ../ch12/.venv/Scripts/activate`.

**To begin again**, delete `brokerage.duckdb`, and make it again with the second line. Only `break.sql` changes it.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Three questions of your own

They are in the chapter. For the first, change the files in `eight/`, and run this after each change:

```
python review.py eight nasty.sql
```

Do it after Part A, because Part A expects the eight as they were. The answers are in `answers/`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 21 left it, with everything committed on `main`. Ada's last commit there is called *Load the rates and write a month's report in one program*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | `nothing found` beside every report, and `95 passed` |
| **May differ** | 116, if your list is newer than Ada's |
| **If it goes wrong** | If a report has a fault, the line says which. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 21** | `labs/project/README.md` gives you the project as it stood at the end of Lab 21 |

Go to your project, switch its environment on, and make a branch:

```
LAB=~/the-data-engineering-path-labs/labs/ch22
cd ~/naija-markets
source .venv/bin/activate
git switch -c checked-answers
cp $LAB/project/check_answers.py src/
cp $LAB/project/test_questions.py tests/
cp $LAB/project/review.md docs/
python src/check_answers.py
```

Then run the tests, commit and merge, as the chapter shows. From now on, a new report needs a line in `src/check_answers.py`. If you forget it, the tests tell you.

If you have added reports of your own to the project, add them to `QUESTIONS` first.

## Your own piece

The chapter says what it should do. Write it in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/nasty_rows.sql
python $LAB/yours.py mine/nasty_rows.sql
```

The program looks at it, and says `works`, or `NOT YET` with a hint. It touches nothing of yours. When it works, keep it:

```
git add mine
git commit -q -m "Write nasty rows of my own"
```

**Without the project**, write the file anywhere, switch on the environment of Part A, and run `python yours.py` with the path of your file, from this folder. If you are stuck, `sample/nasty_rows.sql` is one way to write it.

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
