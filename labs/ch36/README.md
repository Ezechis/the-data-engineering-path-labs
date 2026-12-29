# Lab 36 — Each table says what it needs

"Every morning my page is one day behind." A list of tables was in the wrong order, and nobody saw an error, because yesterday's tables were still there. You will let each table say what it needs, first with a small program, and then with dbt, a tool that many data engineers use.

Time: about 1 hour and 30 minutes. You need the environment of Lab 23, with two more libraries. For Part C you need your project as Chapter 35 left it.

> **Synthetic data.** The office, its clients, its trades and its branches are invented. The trades are those of Labs 34 and 35, a week later.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh`, `evening.py`, `answers/`, `data/` | The store as it was on Friday, 15 January, and what the office answered on each evening after that |
| `tables/`, `list.txt`, `make.py` | One query for each table, the list by the alphabet, and the program that goes through it |
| `last_days.sql` | What do the two pages show in the morning? |
| `models/`, `graph.py` | The same queries, and each says what it needs. The program works out the order from that |
| `first/` | The files of `models/` once more, so that `bash begin.sh` can put them back |
| `circle/` | Two tables that need each other |
| `dbt_project.yml`, `profiles.yml` | What dbt has to know: what belongs to the project, and where the store is |
| `models/about.yml`, `checks/` | What each table means and what it promises, and a check of our own |
| `later/` | Files that the chapter puts in their place later: a table that is added to, a snapshot, and a rule for many tables |
| `look.sql`, `same.sql` | Questions about the store, and two stores side by side |
| `clients.sql`, `seen.sql` | For the second reading: a list that is written over, and what a photograph remembers |
| `answers.sql` | One way to answer the first question |
| `tests/` | The fault of the first section, and that the graph has cured it |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two tables, one with a fault |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries: those of Lab 23, and dbt |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23, and a connection. dbt brings about 60 libraries, some 100 MB to fetch and 400 MB on the disk. If you have no such environment, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch36` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | On your screen, dbt says more than the book shows: the time of day, the seconds, and a line before each table that says `START`. On a slow computer, it may also give you a `[HINT]` about a quicker way to read its files. You can leave that alone. In Part C, the dates and codes of the commits |

```
cd labs/ch36
source ../ch23/.venv/bin/activate
python -m pip install -r requirements.txt
bash begin.sh
cat list.txt
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

**Keep to the two versions** that `requirements.txt` names. dbt 2 is a new program with the same name, and in December 2026 it could not open files of our DuckDB.

The lab makes `store.duckdb`, and a few copies of it. If you want to begin again, type `bash begin.sh`. It makes the store as it was on that Friday, and it puts the book's files back into `models/`. So if you have changed one of these and want to keep it, copy it to another folder first.

## Part A. Prove that your computer agrees with the book

Leave DuckDB first, if it is open. The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. dbt needs some seconds to wake up, and the script wakes it more than twenty times, so it takes from five to fifteen minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. One way to answer the first is in `answers.sql`: `duckdb store.duckdb < answers.sql`. When all is well, it finds nothing.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 35 left it, with everything committed on `main`, and the folder `~/office`. Ada's last commit there is called *Do one night's work as often as we like, and keep a book of the runs*, and `git log --oneline -1` shows yours. A connection, for the libraries |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The two lines of `src/same.py`, what each night takes in and which days it touches, the week at the end, and `198 passed` |
| **May differ** | The codes of the commits, the times in `docs/runs.csv`, and the seconds that the tests take |
| **If it goes wrong** | If the connection breaks off while the libraries come, type the same line again. A build that fails says which check was red, and the old database stays. You are on a branch, so `main` is safe |
| **If you skipped Lab 35** | `labs/project/README.md` gives you the project as it stood at the end of Lab 35, and the office beside it |

Go to your project, switch its environment on, make a branch, and fetch the libraries. This takes ten minutes or more on a slow line.

```
LAB=~/the-data-engineering-path-labs/labs/ch36
cd ~/naija-markets
source .venv/bin/activate
git switch -c tables-as-code
cp $LAB/project/requirements-dev.txt .
python -m pip install -q -r requirements-dev.txt
```

Put the database aside as it is, so that you can compare. Then the folder `star`, its list and its program go, and dbt's files come.

```
cp work/markets.duckdb work/before.duckdb
git rm -q -r star src/materialize.py tests/test_star.py
cp -r $LAB/project/{models,macros} .
cp $LAB/project/{dbt_project,profiles}.yml .
cp $LAB/project/{night,make_db}.sh .
cp $LAB/project/night.py src/
cp $LAB/project/{tables,which-model,one-night}.md docs/
cp $LAB/project/README.md .
cp $LAB/project/{star,test_models,test_night,test_questions,test_design_page}.py tests/
printf '\n# What dbt writes, and can write again\ntarget/\nlogs/\n' >> .gitignore
```

(If you have written something of your own into the project's `README.md` or into one of those three pages in `docs`, copy it to another folder first, and put it back afterwards.)

Make everything, and lay the new database beside the old one. They should not differ in one row.

```
bash make_db.sh | tail -n 1
python src/same.py work/before.duckdb work/markets.duckdb
```

What hangs on the list of branches? And what is the table of the holdings made from?

```
dbt -q ls --resource-type model --select source:brokerage.branches+
dbt -q ls --resource-type model --select +fact_holdings
```

The week from 18 to 22 January. Ask at five, and do the night's work.

```
for day in 18 19 20 21; do (cd ~/office && python office.py until "2027-01-$day 17:00") && bash ask_office.sh; bash night.sh 2027-01-$day; done
```

On Friday ask for everything as well. Then the short way and the long way, as last week.

```
(cd ~/office && python office.py until "2027-01-22 17:00") && bash ask_office.sh
python src/take_in.py everything
bash night.sh 2027-01-22
cp work/markets.duckdb work/by_night.duckdb
bash make_db.sh | tail -n 1
python src/same.py work/by_night.duckdb work/markets.duckdb
```

Look at the week, and at the words that stand beside a table. Run the tests, commit and merge:

```
duckdb work/markets.duckdb -c "SELECT day, count(*) AS trades, sum(naira) AS naira FROM fact_trades WHERE day >= '2027-01-18' GROUP BY day ORDER BY day"
duckdb -line work/markets.duckdb -c "SELECT comment FROM duckdb_tables() WHERE table_name = 'fact_holdings'"
python -m pytest -q
git add .gitignore README.md dbt_project.yml profiles.yml models macros src docs tests raw requirements-dev.txt make_db.sh night.sh
git commit -m "Let each table say what it needs, and let dbt find the order"
git switch main
git merge tables-as-code
git branch -d tables-as-code
```

## Your own piece

The chapter says what it should be. Write your table in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/month_page.sql
python $LAB/yours.py mine/month_page.sql
```

The program puts your table among those of the lab, makes them all for two evenings, and looks whether yours comes at its place. It works in a store of its own, and changes nothing of yours.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/month_page.sql` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, `dbt: command not found`, or `No module named …` | The environment is off, or dbt is not in it. Switch it on, as in the first table, and type `python -m pip install -r requirements.txt` |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| dbt says `No dbt_project.yml found` | You are in another folder. dbt works only where that file is |
| `Table with name answers does not exist!` | The store has not been made yet. `bash begin.sh` |
| `Trying to create an incremental model without the unique_key`, or a parsing error with a line number | A line in a `.sql` or `.yml` file is not as it was. In YAML, the spaces at the beginning count. `git diff` shows what is different from the book's file |
| A table is not made, and dbt says `SKIP` | A check above it was red. Look for the line with `FAIL`, or `ERROR` |
| Your numbers are not those of the book | The store stands at another evening, or a file was not put back. `bash begin.sh`, and then the commands from section 36.1 on. If you are in section 36.5 or 36.6, `bash begin.sh 20` brings you to the evening of the 20th with everything made, and in section 36.7 it is `bash begin.sh 21` |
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

`bash begin.sh`

`rm -rf *.duckdb target logs good_app_page.sql my_output.txt`

The first line puts the files in `models/` back. The second takes away what the lab has made, and all of it can be made again.
