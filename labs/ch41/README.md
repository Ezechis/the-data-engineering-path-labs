# Lab 41 — Six weeks at the firm

"Is Kano closed?" No letter has gone to Kano for twelve days. The firm has a watch, it had seen that, and it had said so, in one of 428 messages that nobody read. In this lab you play six weeks at the firm. You ask how long a silence may last, what is waiting, who has too much, and what is late. You turn 428 messages into a few that somebody can act on, and then you let your watch live through the same days once more.

Time: about 1 hour and 30 minutes. You need the environment of Lab 23. For Part C you need your project as Chapter 40 left it.

> **Synthetic data.** The firm, its branches, its clients, every trade, every letter and every evening are invented.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Puts everything back to the beginning: the six weeks, and the database |
| `make_month.py` | Plays the firm from 4 January to 15 February 2027. Do not read it too early: it says what goes wrong, and when |
| `load.sql` | Puts the six weeks into five small tables |
| `old_watch.sql` | The watch that nobody listened to, and its 428 messages |
| `checks/` | Five questions for the new watch. The first four lines of each say what the trouble is, whom to tell, who minds, and which page helps |
| `watch.py` | Asks the questions: once (`look`), for all the days again (`play`), or for the page on the desk (`morning`) |
| `alive.py` | Is the watch still looking? |
| `pages/` | What to do when it rings, one page for each question |
| `accounts/` | What happened in Kano, written down when it was over |
| `sample/` | The other questions of the chapter, and two of "your own pieces", one that is not good enough |
| `answers/` | Two checks for the first question in the chapter |
| `yours.py` | Looks at your own piece |
| `tests/` | A firm with two branches, in which one thing goes wrong, or nothing |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | DuckDB and pytest. You have both from Lab 23 |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23, and nothing more. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch41` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Nothing in this lab, except how long it takes |

```
cd labs/ch41
source ../ch23/.venv/bin/activate
bash begin.sh
duckdb month.duckdb < old_watch.sql
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

The sections hardly build on each other. Two things have to be there: the database, which `begin.sh` makes, and the old watch's messages for section 41.8, which the second command makes. If something has gone wrong, type both once more. `python watch.py play` goes through 333 half hours, and takes from five seconds to half a minute.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes from one to five minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. Begin with `bash begin.sh`. For the first one, put your check into a folder of its own, and ask it there:

```
mkdir -p mine
cp checks/3_uneven.sql mine/too_little.sql
nano mine/too_little.sql
python watch.py look "2027-02-05 16:00" --checks mine
```

For the second one, do not change `watch.py` itself. Make a copy that forgets sooner:

```
sed "s/^QUIET = timedelta(days=1) /QUIET = timedelta(hours=1) /" watch.py > forgetful.py
python forgetful.py play
```

The third one needs only paper.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 40 left it, with everything committed on `main`. Ada's last commit there is called *Look at an evening before anybody uses it*, and `git log --oneline -1` shows yours. Beside it, `~/office` from Lab 34, whose data now goes on into February |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own |
| **Should match the book** | What `watch.py` says about each evening, and on which evening it says it first |
| **May differ** | The codes of the commits, and the minutes. The gate takes as long as in Lab 39. If you have fetched newer dollar rates than Ada, `watch.py` says another day there |
| **If it goes wrong** | `watch.py` changes nothing in the database, so you can ask it again. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 40** | `labs/project/README.md` gives you the project as it stood at the end of Lab 40, with the office and the exchange beside it |

Three questions, a program that asks them, and a page for whoever is rung up:

```
LAB=~/the-data-engineering-path-labs/labs/ch41
cd ~/naija-markets
source .venv/bin/activate
git switch -c ring
mkdir -p checks/watch docs/what-happened
cp $LAB/project/watch/*.sql checks/watch/
cp $LAB/project/watch.py src/
cp $LAB/project/test_watch.py tests/
cp $LAB/project/{when-it-rings,evening,what-we-ask}.md docs/
cp $LAB/project/README.md .
python -m pytest -q tests/test_watch.py tests/test_promises.py
```

(If you have written something of your own into the project's `README.md` or into one of the pages in `docs/`, copy it to another folder first, and put it back afterwards.)

It is Monday, 15 February, half past seven. Nobody has begun the evening yet:

```
(cd ~/office && python office.py until "2027-02-15 17:00")
python src/watch.py 2027-02-15
```

Then the evening is made, and the watch can ask the rest. `--try` looks, and writes nothing down:

```
bash ask_office.sh
bash night.sh 2027-02-15
for day in 10 11 12; do python src/watch.py 2027-02-$day --try | tail -n 1; done
python src/watch.py 2027-02-15
python src/watch.py 2027-02-15
```

On Tuesday morning the line to Kano comes back:

```
(cd ~/office && python office.py until "2027-02-16 17:00")
bash ask_office.sh
bash night.sh 2027-02-16
tail -n 2 docs/runs.csv
python src/watch.py 2027-02-16
cat docs/troubles.csv
```

Last, the account of what happened, the commit, and the gate:

```
cp $LAB/accounts/2027-02-04-kano.md docs/what-happened/
git status --short
git add README.md checks docs raw src tests
git commit -m "Ring when it matters, and say it once"
git push shared ring:main
git switch main
git merge ring
git branch -d ring
```

## Your own piece

The chapter says what it should be. Write your three files in your project, in the folder `mine/watch41`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine/watch41
cp $LAB/sample/light/* mine/watch41/
nano mine/watch41/came.csv
nano mine/watch41/check.sql
nano mine/watch41/page.md
(cd $LAB && python yours.py ~/naija-markets/mine/watch41)
```

**Without the project**, make the folder anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/light` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named duckdb`, or `duckdb: command not found` | The environment is off. Switch it on, as in the first table |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Table with name lines does not exist` | `bash begin.sh` has not run yet, or not in this folder |
| `Table with name messages does not exist` | The old watch has not spoken yet: `duckdb month.duckdb < old_watch.sql` |
| `database is locked`, or `Conflicting lock is held` | The database is still open in another window. Close DuckDB there |
| `No such file or directory: 'said.csv'` | `python watch.py morning` reads what `python watch.py play` has written. Play first |
| Every branch rings each evening | `checks/1_quiet.sql` is still the one from "Break it on purpose". `git restore checks/1_quiet.sql` puts the book's back |
| In Part C: `No such file or directory: …/office/office.py` | Your office is not there. `labs/project/README.md` gives you the project as Lab 40 left it, with the office and the exchange beside it |
| In Part C: the office ends in January | The office's data of Lab 40 is missing: `cp $LAB/../ch40/project/saved.csv ~/office/data/` |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| In Part C: the gate says NO | Read the lines under it, as in Lab 39. Whatever is missing there is missing in the commit |

## If you skipped something

- **Lab 23.** Make an environment here, as in the table above. Lab 41 needs nothing else from it.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** The lab of Chapter 42 does not need it, and its Part C does.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`bash begin.sh` puts everything back to the beginning. To take away everything that was made: `rm -r month month.duckdb`, and the environment, if you made one here: `rm -r .venv`.
