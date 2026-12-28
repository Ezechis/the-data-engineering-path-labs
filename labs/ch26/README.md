# Lab 26 — How long do they wait, and what did you promise?

You will look at a month of visits to the brokerage's client page, and find an afternoon that the average hides. Then you will watch a queue grow, and write down promises that a program can check. In Part C your own project gets a page of promises.

Time: about 1 hour. You need the environment of Lab 23, and nothing new. For Part C you need your project as Chapter 25 left it.

> **Synthetic data.** The visits to the client page are made up by a formula, in `make_visits.py`. So are all the waits in the queues.

## What is here

| File | What it holds |
| --- | --- |
| `make_visits.py` | Makes up 33,032 visits, the same ones every time, and writes `work/visits.csv` |
| `questions.sql`, `break.sql`, `answers.sql` | The SQL of the chapter, step by step |
| `how_busy.py` | One server and a queue: how long people wait when it gets busier |
| `average_wait.py` | Holds the rule of section 26.6 against two kinds of work |
| `try_again.py` | When it helps to ask again, and when it does not |
| `waiting.py`, `everybody_again.py` | For the second reading |
| `tests/` | The promise holds at 40 requests in a second, and breaks at 42 |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch26` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch26
source ../ch23/.venv/bin/activate
python make_visits.py
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

For the SQL, start `duckdb` in this folder.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. These waits are worked out and not measured, so they are the same on a fast computer and on a slow one.

## Part B. Questions of your own

Answer the three questions in the chapter. The SQL for Question 1 is in `answers.sql`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 25 left it, with everything committed on `main`. Ada's last commit there is called *Keep every file as it came, and hold it against what was agreed*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The five promises and their limits, 1.7 in 100 on the last line, and `137 passed` |
| **May differ** | Every other number. If your newest rate is more than five days old, a second promise is broken, and the program is right to say so |
| **If it goes wrong** | The code 1 after `promises.py` is no fault, because one promise is broken. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 25** | `labs/project/README.md` gives you the project as it stood at the end of Lab 25 |

Go to your project, switch its environment on, make a branch, and bring in the program and the page.

```
LAB=~/the-data-engineering-path-labs/labs/ch26
cd ~/naija-markets
source .venv/bin/activate
git switch -c promises
cp $LAB/project/promises.py src/
cp $LAB/project/what-we-ask.md docs/
cp $LAB/project/test_promises.py tests/
python src/promises.py; echo "code: $?"
```

**You should see `code: 1`, and that is right.** One of the five promises is broken, so the program ends with 1, as Chapter 8 taught it. The last line of its table must say `BROKEN`, and the four above it `kept`. If you see an error with `Traceback` in it, that is something else, and needs a look.

It makes the whole database again in order to see how long that takes. Then read `docs/what-we-ask.md`, and make it yours. Which limits would *you* sign? If you change one, change it in `src/promises.py` too. The test compares the two.

- **One promise is broken, and should be:** 1.7 lines in 100 could not be read. **If a second one is broken**, it is probably the age of the newest rate. Fetch the list again: `python src/fetch_list.py cbn_history`, and then run the promises once more.
- **If your computer needs longer than 120 seconds**, that is your number. Write it down. A promise is about the computer on which it was measured.

Run the tests, commit and merge.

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
| `code: 1` after `promises.py`, and one line that says `BROKEN` | That is the right answer for this project. 1.7 lines in 100 cannot be read, and the promise says 1. Go on |
| Two promises are broken | Read which. If it is the age of the newest rate, fetch a newer list with `python src/fetch_list.py cbn_history` |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete the folder `work` in *this* lab.
