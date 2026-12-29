# Lab 34 — Only what is new

"We both have 342 trades." You will ask an office for its trades every evening for a week, end up with the right number and the wrong money, and find the five trades that are to blame.

Time: about 1 hour and 15 minutes. You need the environment of Lab 23. For Part C you need your project as Chapter 33 left it.

> **Synthetic data.** The office, its clients, its trades and its visitors are invented. The trades of 2026 are those of Lab 30, and three weeks of January 2027 have been added.

## What is here

| File | What it holds |
| --- | --- |
| `office.py`, `data/saved.csv` | The office's own system, played by a small program. The file has one line for each time that somebody pressed *Save* |
| `take_in.py` | **Cards 10 and 11, the Full Loader and the Incremental Loader.** Asks the office for everything, or for what is new, and keeps the answer |
| `land.py`, `safely.py` | **Card 12, the Immutable Raw Layer.** From your project. They keep every answer as it came |
| `play.py` | Makes the table of trades from the answers that were kept, the oldest first |
| `compare.py` | Lays two tables of trades side by side |
| `evenings.sh` | Plays several evenings, and asks the same on each |
| `marks.sql` | What the office answers at one moment |
| `collect.py`, `inbox/`, `later/` | For the second reading: files that somebody else puts into your folder |
| `answers.sql` | One way to answer the first question |
| `tests/` | The week again, each time with another question |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/`, `data/visits.csv` | Your own piece: the program that looks at it, two questions, one with a fault, and the visitors' book |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch34` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch34
source ../ch23/.venv/bin/activate
python office.py until "2027-01-04 17:00"
python take_in.py everything
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

The lab makes `office.duckdb`, `trades.duckdb` and the folder `raw`. If you want to begin again, see "Tidy up".

## Part A. Prove that your computer agrees with the book

Leave DuckDB first, if it is open. The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes one to two minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. One way to answer the first is in `answers.sql`. It reads the files in `raw/`, so type `duckdb < answers.sql` when you have come to the end of section 34.8.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 33 left it, with everything committed on `main`. Ada's last commit there is called *Say which model we chose and why, and share the months of the branches*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets`. The office gets a folder of its own, `~/office` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The rows and bytes of each answer, 309 trades on Monday and 342 on Friday, the refusal in the middle, and `192 passed` |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | `fact_trades: REFUSED` is meant to happen, once. If it comes again later, `public_holidays.csv` or `dim_day.sql` was not copied. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 33** | `labs/project/README.md` gives you the project as it stood at the end of Lab 33 |

Go to your project, switch its environment on, make a branch, and give the office a folder.

```
LAB=~/the-data-engineering-path-labs/labs/ch34
cd ~/naija-markets
source .venv/bin/activate
git switch -c ask-the-office
mkdir ~/office
cp -r $LAB/office.py $LAB/data ~/office/
```

Now let it be Monday in the office, ask for everything, once, and put the answer together. The round brackets mean: go there for what is inside them, and come back. The last line counts how many trades are the same as in the list that was brought to you in December. It must be all 300.

```
cp $LAB/project/{take_in,play}.py src/
cp $LAB/project/agreements/*.json agreements/
(cd ~/office && python office.py until "2027-01-04 17:00") && python src/take_in.py everything
python src/play.py
duckdb -c "SELECT count(*) AS the_same FROM (SELECT * FROM 'work/trades.parquet' INTERSECT FROM read_csv('raw/trades/2026-12-24/1/trades.csv'))"
```

So the two old lists are not needed any more. Take their agreements away, let the office's answers in, and make the database. **It will refuse**, and the chapter says why.

```
git rm -q agreements/{trades,trade_branch}.json
cp $LAB/project/{make_db,ask_office}.sh .
cp $LAB/project/{how-it-comes,tables}.md docs/
cp $LAB/project/test_{office,home}.py tests/
bash make_db.sh | tail -n 8
duckdb work/markets.duckdb -c "SELECT count(*) AS trades, max(trade_date) AS the_last FROM trades"
```

Give the star the days of January, and the first holiday of the year:

```
python src/land.py keep public_holidays 2027-01-04 $LAB/project/public_holidays.csv
cp $LAB/project/dim_day.sql star/
bash make_db.sh | tail -n 8
```

Then four evenings, and on Friday everything:

```
(cd ~/office && python office.py until "2027-01-05 17:00") && bash ask_office.sh
(cd ~/office && python office.py until "2027-01-06 17:00") && bash ask_office.sh
(cd ~/office && python office.py until "2027-01-07 17:00") && bash ask_office.sh
(cd ~/office && python office.py until "2027-01-08 17:00") && bash ask_office.sh
python src/take_in.py everything
bash make_db.sh | grep -e "the office has" -e fact_trades -e made
```

Look at the week, run the tests, commit and merge:

```
duckdb work/markets.duckdb -c "SELECT d.day, d.weekday, count(f.trade_id) AS trades, sum(f.naira) AS naira FROM dim_day AS d LEFT JOIN fact_trades AS f USING (day) WHERE d.day BETWEEN '2027-01-01' AND '2027-01-10' GROUP BY ALL ORDER BY d.day"
python -m pytest -q
git add raw agreements src star docs tests make_db.sh ask_office.sh
git commit -m "Ask the office every evening, and keep every answer"
git switch main
git merge ask-the-office
git branch -d ask-the-office
```

Read `docs/how-it-comes.md`, and make the last line true for your project.

## Your own piece

The chapter says what it should do. Write your question in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/new_visits.sql
python $LAB/yours.py mine/new_visits.sql
```

The program asks your question on five evenings, and looks whether a visitor is missing at the end. It changes nothing.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/new_visits.sql` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `ERROR: there is no office at …`, or `Cannot open database "office.duckdb"` | Nobody has started the office yet. `python office.py until "2027-01-04 17:00"`, with the moment that you want. In Part C, type the whole line that begins with `(cd ~/office` |
| `REFUSED: there is no answer from the office in raw/ yet` | `python take_in.py everything` comes before `python play.py` |
| `ERROR: there is nothing yet. Take in everything first` | `new` needs something to begin from. `python take_in.py everything` |
| Your numbers are not those of the book | You have asked on another evening, or twice. Begin the section again: `mv raw raw_old`, and then its first command |
| `mv: cannot overwrite 'first_week/raw'`, or `raw` is suddenly inside another folder | You have done this section before. Take the old folder away first: `rm -rf first_week` |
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

`rm -rf raw every_evening first_week good_week *.duckdb numbers.csv set_aside.txt my_output.txt`

All of that can be made again. The office's own file is `data/saved.csv`, and nothing here changes it.
