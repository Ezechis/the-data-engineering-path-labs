# Lab 38 — Running by itself

Four letters went out, and only one of them was right. No program had an error in it. A clock had begun them, and a clock knows only what time it is. In this lab you give the evening a plan, a diary and somebody who looks after both. Then it can wait for a list that is late, try again when a machine is busy, stop when a price cannot be true, and catch up after the light has been off.

Time: about 1 hour and 30 minutes. This lab makes an environment of its own. For Part C you need your project as Chapter 37 left it.

> **Synthetic data.** The town, its exchange, its clients and its prices are invented. The holidays in `holidays.csv` are real days of 2024 and 2025, and the chapter says where they come from.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh`, `town.py`, `week.csv` | The town, with a clock of its own, and what happens in it from 25 to 29 January 2027. `begin.sh` puts everything back to Monday, a quarter to six |
| `door.py`, `exchange/` | The door of the exchange, where the closing prices are put up |
| `office/` | Who has what, and the trades of the week |
| `steps.py` | The steps of an evening, one at a time |
| `crontab.txt`, `cron.py` | The table of the clock, and a clock that plays some days in a few seconds |
| `letters.py` | What one client read, and what should have been there |
| `plan.toml`, `foreman.py`, `crontab_foreman.txt` | The plan, the foreman who goes through it, and the one line that is left for the clock |
| `holidays.csv`, `days.py` | On which days is the exchange open? And since when has anybody known? |
| `in_dagster.py` | The same plan in Dagster |
| `when_it_comes.py`, `which_day.py` | For the second reading: begun by something that happens, and which day is meant |
| `tests/` | The foreman, with steps that are played |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two answers, one that is not good enough |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries of this lab: Dagster with its page, pytest, and the rules of the world's clocks |
| `tour_output.txt` | Ada's Part C, as it was recorded, and what a clock's empty room looks like |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | A connection. There is about 45 MB to fetch, and it is 230 MB on the disk |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch38` |
| **Environment** | One of its own, which you make now, in the folder `.venv` of this lab |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Nothing in Parts A and B. In Part C, the codes of the commits, and how long you wait |

```
cd labs/ch38
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash begin.sh
```

**In Git Bash on Windows**, write `python` in place of `python3`, and `source .venv/Scripts/activate`.

If you want to begin again, type `bash begin.sh`. The clock of the town goes back to Monday, and everything that was made in the evenings is taken away. If you have changed the plan as the chapter says, the old one comes back too.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. The script plays the whole week twice, and it begins Dagster seven times. That takes from two to six minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. The files that you change are `plan.toml` and `week.csv`. Before you change one, copy it to `plan_old.toml` or `week_old.csv`, and `bash begin.sh` brings it back.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 37 left it, with everything committed on `main`. Ada's last commit there is called *Add up the exchange's list, one line at a time, and let two readers look at every program*, and `git log --oneline -1` shows yours. A connection, 320 MB on the disk, and port 3000 free |
| **Folder** | `~/naija-markets`, in **two windows** |
| **Environment** | The project's own in both windows. Dagster gets another one, in `.venv-dagster`, and you never switch that one on |
| **Should match the book** | Which steps are done, and in which order. The numbers of trades, and the firm's part of the market |
| **May differ** | The codes of the commits, and how long you have to wait. An evening takes one or two minutes on a slow computer |
| **If it goes wrong** | `docs/evening.md` has a part called *Stopped*. If the page does not open, something else may be using port 3000: look for a second window with Dagster in it |
| **If you skipped Lab 37** | `labs/project/README.md` gives you the project as it stood at the end of Lab 37 |

**The first window.** The plan, and a home for the foreman:

```
LAB=~/the-data-engineering-path-labs/labs/ch38
cd ~/naija-markets
source .venv/bin/activate
git switch -c by-itself
mkdir -p flow/home
cp $LAB/project/{evening,diary,test_evening}.py $LAB/project/{foreman.sh,closed.csv} flow/
cp $LAB/project/dagster.yaml flow/home/
cp $LAB/project/{requirements-dagster.txt,pyproject.toml,README.md} .
cp $LAB/project/evening.md docs/
printf '\n# The foreman: an environment of its own, and its diary\n.venv-dagster/\nflow/home/*\n!flow/home/dagster.yaml\n' >> .gitignore
python3 -m venv .venv-dagster
.venv-dagster/bin/python -m pip install -q -r requirements-dagster.txt
bash flow/foreman.sh test
```

(In Git Bash on Windows, write `python` in place of `python3`, and `.venv-dagster/Scripts/python` in place of `.venv-dagster/bin/python`. If you have written something of your own into the project's `README.md`, copy it to another folder first, and put it back afterwards.)

The world goes on for a week. The office gets its new trades, and the exchange its five lists. They take 90 MB, outside your project. Only Monday's is marked as complete.

```
cp $LAB/project/saved.csv ~/office/data/
for day in 25 26 27 28 29; do python $LAB/../ch37/exchange.py 2027-01-$day 1 ~/exchange/2027-01-$day.csv; done
touch ~/exchange/2027-01-25.csv.done
```

**The second window.** Begin the foreman, and leave it alone. When it says `Serving dagster-webserver`, the page is ready: `http://localhost:3000`.

```
cd ~/naija-markets
source .venv/bin/activate
PAUSE=20 bash flow/foreman.sh begin
```

**The first window again.** Five o'clock on Monday, and nobody types anything. When all four boxes are green, ask for the diary.

```
(cd ~/office && python office.py until "2027-01-25 17:00")
bash flow/foreman.sh diary
```

On Tuesday the list is late. Look at the diary after a minute, hang up the sign, and look again. (Do it within four minutes. After 14 looks, `market` gives up.)

```
(cd ~/office && python office.py until "2027-01-26 17:00")
bash flow/foreman.sh diary | tail -n 4
touch ~/exchange/2027-01-26.csv.done
bash flow/foreman.sh diary | tail -n 5
```

Now the light goes. Press `Ctrl` and `C` in the second window. Two evenings pass without anybody, and on Friday at five the computer comes on again. Begin the foreman in the second window with the same line as before, and wait until the three evenings are done.

```
touch ~/exchange/2027-01-{27,28,29}.csv.done
(cd ~/office && python office.py until "2027-01-29 17:00")
bash flow/foreman.sh diary | tail -n 15
```

Then the readers, the tests, and the commit:

```
python src/market.py ours
mypy && ruff check
python -m pytest -q
git add .gitignore README.md docs flow pyproject.toml raw requirements-dagster.txt
git commit -m "Let the evening run by itself, and wait for what is not there yet"
git switch main
git merge by-itself
git branch -d by-itself
```

## Your own piece

The chapter says what it should be. Copy the lab's plan into your project, and change it there:

```
mkdir -p mine
cp $LAB/plan.toml mine/plan.toml
nano mine/plan.toml
(cd $LAB && python yours.py ~/naija-markets/mine/plan.toml)
```

The program begins nothing real. A stand-in answers for each step, on a good evening and on four bad ones.

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/good_plan.toml` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named dagster` | The environment of *this* lab is off. `source .venv/bin/activate`, in this folder |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| The foreman says something else than the book | It goes by the town's clock and by its diary. `bash begin.sh`, and then the lines of the section from its beginning |
| `REFUSED: these steps wait for each other` | The plan goes round in a circle. You are in the first *Break it on purpose*, or your own plan has a slip. `bash begin.sh` brings the lab's plan back, if you kept it as `plan_old.toml` |
| `No time zone found with key Africa/Lagos` | Your computer has no list of the world's clocks. `python -m pip install tzdata` |
| `SupersessionWarning: … Use 'dg dev' instead` | The makers of Dagster have a newer command, in a package of its own. In the version of this lab, the old one does all that you need |
| Part C: the page does not open | Look at the second window. If it says that the port is in use, there is another Dagster somewhere. Close that one |
| Part C: `table alembic_version already exists` | Two programs were making the diary at the same time. Begin the foreman again, and wait until it says `Serving dagster-webserver` |
| Part C: an evening does not begin | It begins when the office's clock is past five. `(cd ~/office && python office.py now)` shows it. Then wait half a minute |
| Part C: `market` is red on Tuesday, and its last words are `is not complete yet` | It has looked 14 times, and given up. Hang up the sign with `touch ~/exchange/2027-01-26.csv.done`. Then open the run on the page, and choose "Re-execute from failure" |
| Part C: a step is red | Click on it, and read what the program said. `docs/evening.md` says what comes then |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Lab 39 looks at the whole project, the foreman's files among them. Before its Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`bash begin.sh && rm -rf in work my_output.txt .venv`

The environment is 230 MB, and no later lab needs it. Your project has one of its own. The ten big lists of Labs 37 and 38 are in `~/exchange`, and they can be made again.
