# Lab 35 — As often as you like

"Congratulations on Thursday!" A job ran three times on one morning, and counted one day three times. You will make one that may run as often as anybody likes: twice, in the wrong order, killed in the middle, or for a whole week at once.

Time: about 1 hour and 15 minutes. You need the environment of Lab 23. For Part C you need your project as Chapter 34 left it.

> **Synthetic data.** The office, its clients, its trades, its visitors, the bank and the rates are invented. The trades are those of Lab 34.

## What is here

| File | What it holds |
| --- | --- |
| `office.py`, `data/saved.csv` | The office's own system, as in Lab 34 |
| `tunde.py`, `begin.sh` | The job that adds yesterday, and the page as it left it on Tuesday morning |
| `page.sql`, `page_by_day.sql` | One day of the sales page, and the page as the head of sales sees it |
| `day.py` | **Card 13, the Slice Overwrite**, and the book of the runs. It makes the days that you name |
| `clock.sql`, `pairs.sql`, `whole_day.sql` | Which day is it? And two ways to use the right tool on the wrong thing |
| `put_in.py`, `upsert.sql`, `careful.sql`, `answers/` | **Card 14, the Keyed Upsert**, without and with a look at the stamp, and two answers of the office |
| `versions.sql`, `rates/` | **Card 15, Append and Resolve**, and two lists of the bank |
| `same_page.sql` | Lays two pages side by side |
| `pay.py` | For the second reading: a payment, and a bank whose answers get lost |
| `mornings.sh`, `late.sql` | For the second reading: what comes late |
| `answers.sql` | One way to answer the first question |
| `tests/` | Everything that can happen to a job, done to this one |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/`, `data/visits.csv` | Your own piece: the program that looks at it, two loads, one with a fault, and the visitors' book |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch35` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch35
source ../ch23/.venv/bin/activate
bash begin.sh
python tunde.py
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

The lab makes `office.duckdb`, `page.duckdb`, `trades.duckdb` and `bank.duckdb`. If you want to begin again, type `bash begin.sh`: it makes the page as it was on that Tuesday.

## Part A. Prove that your computer agrees with the book

Leave DuckDB first, if it is open. The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes one to two minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. One way to answer the first is in `answers.sql`. It asks the book of the runs, so type `duckdb page.duckdb < answers.sql` when you have come to the end of section 35.9. After section 35.10, that page is called `first_page.duckdb`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 34 left it, with everything committed on `main`, and the folder `~/office`. Ada's last commit there is called *Ask the office every evening, and keep every answer*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | What each night takes in and which days it makes again, the line of `src/same.py`, and `200 passed` |
| **May differ** | The codes of the commits, the times in `docs/runs.csv`, and the seconds that the tests take |
| **If it goes wrong** | A night that was `REFUSED` has changed nothing: look at the reason, and type the line again. If the tables have got into a state that you do not understand, `bash make_db.sh` makes them all from `raw/`. You are on a branch, so `main` is safe |
| **If you skipped Lab 34** | `labs/project/README.md` gives you the project as it stood at the end of Lab 34, and the office beside it |

Go to your project, switch its environment on, and make a branch.

```
LAB=~/the-data-engineering-path-labs/labs/ch35
cd ~/naija-markets
source .venv/bin/activate
git switch -c one-night
```

The night's work, a program that lays two databases side by side, and a table that says which answers are in. Two files of the star get one line more. Then make everything once, so that this table is there.

```
cp $LAB/project/{night,same}.py src/
cp $LAB/project/{night,make_db}.sh .
cp $LAB/project/{answers_in,load_answers}.sql sql/
cp $LAB/project/{fact_trades,wide_trades}.sql star/
cp $LAB/project/{tables,one-night}.md docs/
cp $LAB/project/test_{night,design_page}.py tests/
bash make_db.sh | tail -n 1
```

Monday, 11 January. Ask at five, and do the night's work. Then do it again.

```
(cd ~/office && python office.py until "2027-01-11 17:00") && bash ask_office.sh
bash night.sh 2027-01-11
bash night.sh 2027-01-11
```

From Tuesday to Thursday, somebody asks the office every evening, and nobody does the night's work.

```
for day in 12 13 14; do (cd ~/office && python office.py until "2027-01-$day 17:00") && bash ask_office.sh; done
```

On Friday morning, catch up. Look at the days that are made again: on Thursday there is one from the week before.

```
for day in 12 13 14; do bash night.sh 2027-01-$day; done
```

On Friday evening ask for everything as well, do the night's work, and put the result aside. Then make all the tables from the beginning, and lay the two side by side.

```
(cd ~/office && python office.py until "2027-01-15 17:00") && bash ask_office.sh
python src/take_in.py everything
bash night.sh 2027-01-15
cp work/markets.duckdb work/by_night.duckdb
bash make_db.sh | tail -n 1
python src/same.py work/by_night.duckdb work/markets.duckdb
cat docs/runs.csv
```

Look at the week, run the tests, commit and merge:

```
duckdb work/markets.duckdb -c "SELECT day, count(*) AS trades, sum(naira) AS naira FROM fact_trades WHERE day >= '2027-01-11' GROUP BY day ORDER BY day"
python -m pytest -q
git add raw src sql star docs tests make_db.sh night.sh
git commit -m "Do one night's work as often as we like, and keep a book of the runs"
git switch main
git merge one-night
git branch -d one-night
```

Read `docs/one-night.md`. It says what to do when a night was missed.

## Your own piece

The chapter says what it should do. Write your load in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/visits_day.sql
python $LAB/yours.py mine/visits_day.sql
```

The program does to it whatever can happen to a job: it runs it twice, in the wrong order, after a correction, and with the light going out. It works in a database of its own, and changes nothing of yours.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/visits_day.sql` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Cannot open file "office.duckdb"`, or `database does not exist` | Nobody has started the office yet. `bash begin.sh`, or `python office.py until "2027-01-15 09:00"` with the moment that you want |
| `Table with name runs does not exist!` | `day.py` makes the book when it runs for the first time. `python day.py 2027-01-14` |
| Your numbers are not those of the book | The office stands at another moment, or a step is missing. `bash begin.sh`, and then the commands of the section from its first line |
| `REFUSED: … has another client or another share` in Part C | The short way cannot do that. `bash make_db.sh` makes everything again |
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

`rm -f *.duckdb careless.py my_output.txt`

All of that can be made again. The office's own file is `data/saved.csv`, and nothing here changes it.
