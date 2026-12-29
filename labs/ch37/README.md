# Lab 37 — One line at a time

"It says Killed." A program tried to hold a year of the exchange in its hands, on a small computer, at two in the morning. You will write one that lets the same list go by one line at a time. Then you give a file a door that closes by itself, load a database in a second and not in an hour, let two programs read your code, and find out why one of three good tools has never heard of Namibia.

Time: about 1 hour and 30 minutes. You need the environment of Lab 23, with four more libraries. For Part C you need your project as Chapter 36 left it.

> **Synthetic data.** The exchange's list is invented, and so are its companies. A program makes it, and it makes the same one on every computer.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh`, `exchange.py` | Two days of the exchange's list, 530,000 lines, and a sample of a thousand |
| `room.py` | Runs a program in a small room, in which it can hold only so many megabytes |
| `all_at_once.py` | What was dealt on each day? Ada's first program, which holds everything |
| `slowly.py`, `by_hand.py`, `belt.py`, `again.py` | Four bags and two ways to unload them, a function that waits, the same question one line at a time, and what a chain cannot do |
| `repeated.py` | Has a line come twice? Two ways to find out, and only one fits |
| `careless.py`, `doors.py`, `deals.py` | A file that looks complete and is not, a door that closes by itself, and a program that uses it |
| `fill.py` | Four ways to put rows into a database |
| `worth.py`, `pyproject.toml` | A program with two slips in it, and what the two readers are told to look for |
| `with_pandas.py`, `with_polars.py`, `with_duckdb.sql` | One question in three tools, and two answers |
| `matrix.py`, `matrix.csv`, `matrix_bola.csv` | Weights, points and reasons, for the night's work and for Bola's charts |
| `race.py` | One question to the whole list, in four ways |
| `biggest.py` | One way to answer the first question |
| `save.py` | For *Break it on purpose*: it says that it has saved something |
| `how_long.py`, `early.py`, `packed/` | For the second reading: which of two programs is quicker? Two stations change places. And a program that can be installed |
| `tests/` | One line at a time, the doors and the loads |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two answers, one that is not good enough |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries: those of Lab 23, and four more |
| `tour_output.txt` | Ada's Part C, as it was recorded, and what was measured |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23, and a connection. The four libraries are 110 MB to fetch and 450 MB on the disk. The lab's own files need 150 MB more. If you have no such environment, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch37` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Every number of seconds and megabytes that `--time` shows, and the profile in the second reading. In Part C, the codes of the commits |

```
cd labs/ch37
source ../ch23/.venv/bin/activate
python -m pip install -r requirements.txt
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

`begin.sh` makes `orders.csv` and `sample.csv` in a few seconds. If you want to begin again, type it again. It also takes away what the chapter has made in between.

**On a Mac**, `room.py` has no wall that it could put up. There, it looks twenty times a second how much the program holds, and stops it. The answers should be the same, but nobody has tried it on a Mac yet.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. The script goes through the big list more than ten times, so it takes from three to six minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. One way to answer the first is in `biggest.py`: `python biggest.py orders.csv`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 36 left it, with everything committed on `main`. Ada's last commit there is called *Let each table say what it needs, and let dbt find the order*, and `git log --oneline -1` shows yours. A connection, for two libraries, and 90 MB on the disk for five lists |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The lines of `src/market.py`, the words of the two readers, and `205 passed` |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | If the connection breaks off while the libraries come, type the same line again. A list that is `REFUSED` leaves nothing behind. You are on a branch, so `main` is safe |
| **If you skipped Lab 36** | `labs/project/README.md` gives you the project as it stood at the end of Lab 36 |

Go to your project, switch its environment on, make a branch, and fetch the two readers.

```
LAB=~/the-data-engineering-path-labs/labs/ch37
cd ~/naija-markets
source .venv/bin/activate
git switch -c one-line-at-a-time
cp $LAB/project/requirements-dev.txt .
python -m pip install -q -r requirements-dev.txt
```

Then the new program, its tests, two pages, and what the readers should look at.

```
cp $LAB/project/pyproject.toml .
cp $LAB/project/market.py src/
cp $LAB/project/test_market.py tests/
cp $LAB/project/{market,which-tool}.md docs/
cp $LAB/project/README.md .
printf '\n# What the two readers remember\n.mypy_cache/\n.ruff_cache/\n' >> .gitignore
```

(If you have written something of your own into the project's `README.md`, copy it to another folder first, and put it back afterwards.)

The exchange gives you a list for each day of the week from 18 to 22 January. They are large, so they stay outside the project. Add each one up, and one of them twice.

```
mkdir -p ~/exchange
for day in 18 19 20 21 22; do python $LAB/exchange.py 2027-01-$day 1 ~/exchange/2027-01-$day.csv; done
for day in 18 19 20 21 22; do python src/market.py take ~/exchange/2027-01-$day.csv; done
python src/market.py take ~/exchange/2027-01-20.csv
python src/market.py ours
```

Now let the two readers look. The first line shows what the type checker says about all your programs, if nobody tells it to look away. Then look with the project's own list.

```
mypy --config-file "" src | tail -n 1
mypy
ruff check
```

Run the tests, commit and merge:

```
python -m pytest -q
git add .gitignore README.md docs pyproject.toml raw requirements-dev.txt src tests
git commit -m "Add up the exchange's list, one line at a time, and let two readers look at every program"
git switch main
git merge one-line-at-a-time
git branch -d one-line-at-a-time
```

## Your own piece

The chapter says what it should be. Write your station in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/no_repeats.py
python $LAB/yours.py mine/no_repeats.py
```

The program puts your station on a belt that never ends, and then on a few short ones. It changes nothing of yours.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/no_repeats.py` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, `mypy: command not found`, or `No module named …` | The environment is off, or the four libraries are not in it. Switch it on, as in the first table, and type `python -m pip install -r requirements.txt` |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `No such file or directory: 'orders.csv'` or `'sample.csv'` | The list has not been made yet. `bash begin.sh` |
| `No such file or directory: 'deals.csv'` | It is made in section 37.5: `python deals.py orders.csv deals.csv` |
| `MemoryError` where the book has an answer | Look at the number after `room.py`. Is it the one in the book? |
| `python fill.py each 200` takes very long | That is the point of it. On an old disk, each of the 200 trips can take a tenth of a second |
| `mypy` finds more than the book | It looks at the files that `pyproject.toml` names. Are you in the lab's folder? |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Lab 38 uses the program `src/market.py`. Before its Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`rm -rf orders.csv sample.csv deals.csv saved.csv four_days.csv strict.py with_all.py piled_up.py pulled.py early.txt late.txt market.duckdb my_output.txt .mypy_cache .ruff_cache`

All of it can be made again. The big lists of Part C are in `~/exchange`. Lab 38 makes the ones that it needs.
