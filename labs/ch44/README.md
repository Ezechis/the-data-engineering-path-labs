# Lab 44 — Print it again

An auditor has a page from 1 February in front of her, and asks for the same page once more. The firm can only print today's number. In this lab you build a table that remembers: every change is an entry in a register, with a number, a name and a reason. You print January as it was, take a mistake back, rename a column without touching a file, put a hundred small files together, and decide what may be thrown away.

Time: about 1 hour. You need the environment of Lab 23. **You need the internet once**, for two small parts of DuckDB (`ducklake`, and `avro` for the second reading). After that everything runs on your own computer, and you need no account anywhere. For Part C you need your project as Chapter 43 left it.

> **Synthetic data.** The firm, its trades, its corrections and its auditor are invented. Id el-Fitr and Easter 2027 stand in the lists on the days on which they were expected.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Puts everything back to Thursday morning, 15 April 2027 |
| `make_office.py` | Makes the 69 evenings, the five corrections, the folder as the firm has it, and the page of 1 February |
| `open.sql`, `lake.py` | Open the register `firm.ducklake`, for SQL and for Python |
| `replay.py` | Brings every evening and every correction, each on its day |
| `crash.py`, `two.py` | Somebody pulls the plug. Two people write at the same time |
| `tidy.py`, `clean.py` | Small files into large ones. What may be thrown away? |
| `prove.py` | Works every version out once more from the lists, without the register |
| `sample/` | The questions of the chapter, and two of "your own pieces", one that is not good enough |
| `answers/` | What the worked answers and "Break it on purpose" use |
| `iceberg/` | A small table of the format Apache Iceberg, for the second reading |
| `yours.py` | Looks at your own piece |
| `tests/` | Six trades, whose sums you can do in your head |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | DuckDB and pytest, which you have from Lab 23 |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you do not have it, the table at the end of this page shows how to make one here. And the internet, the first time |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch44` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | The names of the files in `files/`, which are new each time, and how long it takes |

```
cd labs/ch44
source ../ch23/.venv/bin/activate
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

**The order matters in this lab.** Each step adds an entry to the register, and the numbers of the versions count on. If you have done a step twice, or left one out, your numbers are different from the book's from there on, and nothing is broken. To begin again:

```
bash begin.sh
duckdb < sample/first_day.sql
python crash.py
python replay.py
```

That takes you to section 44.5, and you go on from there.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes from two to five minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. For the first one, begin with a copy of the question for January:

```
cp sample/january_then.sql february.sql
nano february.sql
duckdb < february.sql
```

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 43 left it, with everything committed on `main`. Ada's last commit there is called *Give each program a card of its own*, and `git log --oneline -1` shows yours. Beside it, your second copy in `~/stick/depot`, with the guard from Lab 43. And the internet once, for a small part of DuckDB |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The guard runs in a second terminal, and needs none |
| **Should match the book** | Which versions are made, which are refused, and the page of January |
| **May differ** | The codes of the commits, and how many files the second copy has. If your database stands at a later evening than 16 February 2027, use its date |
| **If it goes wrong** | `lake.py` only reads your database. If the lake itself is in a mess, delete the folder `lake/` and begin it again: today it has one evening in it. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 43** | `labs/project/README.md` gives you the project as it stood at the end of Lab 43, with the stick beside it |

A program that keeps every evening, a second copy that takes the lake along, one more step for the foreman, and a page about it:

```
LAB=~/the-data-engineering-path-labs/labs/ch44
cd ~/naija-markets
source .venv/bin/activate
git switch -c lake
cp $LAB/project/{lake,second_copy}.py src/
cp $LAB/project/test_lake.py tests/
cp $LAB/project/{evening,test_evening}.py flow/
cp $LAB/project/{the-lake,where-it-lives,evening}.md docs/
cp $LAB/project/README.md .
echo "lake/" >> .gitignore
```

(If you have written something of your own into the project's `README.md`, `docs/where-it-lives.md` or `docs/evening.md`, copy it to another folder first, and put it back afterwards. If you have changed `flow/evening.py`, compare the two before you copy.)

Ask the tests, and then keep the first evening:

```
python -m pytest -q tests/test_lake.py tests/test_second_copy.py
bash flow/foreman.sh test
python src/lake.py keep 2027-02-16
python src/lake.py keep 2027-02-16
python src/lake.py close 2027-01
python src/lake.py close 2027-02
python src/lake.py month 2027-01
```

Try it out on a copy, where somebody finds a nought too many:

```
cp work/markets.duckdb work/try.duckdb
python src/lake.py --lake work/try keep 2027-02-16 --from work/try.duckdb
python src/lake.py --lake work/try close 2027-01
duckdb work/try.duckdb "SELECT trade_id, day, branch, naira FROM wide_trades WHERE day = '2027-01-29' ORDER BY naira DESC LIMIT 1"
duckdb work/try.duckdb "UPDATE wide_trades SET naira = naira / 10 WHERE trade_id = (SELECT trade_id FROM wide_trades WHERE day = '2027-01-29' ORDER BY naira DESC LIMIT 1)"
python src/lake.py --lake work/try keep 2027-02-17 --from work/try.duckdb
python src/lake.py --lake work/try month 2027-01
rm -r work/try work/try.duckdb
```

Open the depot with its guard in a **second terminal**:

```
python3 ~/stick/guard.py ~/stick/depot
```

(On Windows, `python` instead of `python3`.) Back in the first one, send the copy, lose the lake, and fetch it back:

```
export DEPOT_KEY=$(cat ~/stick/sender.key)
python src/second_copy.py send
mv lake work/gone
python src/second_copy.py back
python src/lake.py month 2027-01 | head -n 1
unset DEPOT_KEY
rm -r work/gone
```

Last, the commit and the gate. After that, close the depot in the second terminal with Ctrl+C.

```
git status --short
git add .gitignore README.md docs flow src tests
git commit -q -m "Remember what every evening looked like"
git push shared lake:main
git switch main
git merge -q lake
git branch -d lake
```

## Your own piece

The chapter says what it should be. Write your files in your project, in the folder `mine/lake44`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine/lake44
cp -r $LAB/sample/levy/* mine/lake44/
nano mine/lake44/register.csv
nano mine/lake44/papers/january.csv
(cd $LAB && python yours.py ~/naija-markets/mine/lake44)
```

`register.csv` has four columns: `version`, `papers` (the names of all papers that count, with a blank between them), `why` and `name`. A paper is a small CSV file with any columns, and one of them is called `amount`.

**Without the project**, make the folder anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/levy` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named duckdb`, or `duckdb: command not found` | The environment is off. Switch it on, as in the first table |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Failed to download extension "ducklake"`, or `"avro"` | DuckDB fetches this part once, from the internet. Go online, and type the command again. After that it is on your computer |
| `Table with name trades does not exist` | The register is empty. `duckdb < sample/first_day.sql` comes first |
| `Referenced column "naira" not found`, or `"naira_paid"` | The column has one name before section 44.7, and another one after it. Use the name that your version has |
| `Failed to attach DuckLake MetaData …`, with `Could not set lock on file` or `is being used by another process` | Another window has the register open. Close DuckDB there |
| The numbers of your versions are not the book's | You have done a step twice, or left one out. Nothing is broken. If you want the book's numbers, begin again as shown above |
| `diff` prints lines | Look at the first one. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| In Part C: `REFUSED: IO Error`, with the name of `work/markets.duckdb` | Another program has the database open, or `work/` was cleaned. Close the program, or type `bash make_db.sh` |
| In Part C: `REFUSED: 2027-01 was closed already` | You have given the name before. A name is given once |
| In Part C: `Connection refused`, or `REFUSED … no key` | The depot is not open, or `DEPOT_KEY` is empty. The table of Lab 43 has both |
| In Part C: `the lake is open somewhere` | Another window has `lake/register.ducklake` open. Close it there |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| In Part C: the gate says NO | Read the lines under it, as in Lab 39 |

## If you skipped something

- **Lab 23.** Make an environment here, as in the table above. Lab 44 needs nothing else from it.
- **Lab 29.** You need nothing from it. The stock book that the chapter speaks of is in its section 29.6.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** The lab of Chapter 45 does not need it, and its Part C does.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`bash begin.sh` puts everything back to the beginning. To take away everything that was made: `rm -r in folder printed files firm.ducklake`, and the environment, if you made one here: `rm -r .venv`.
