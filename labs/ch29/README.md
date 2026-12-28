# Lab 29 — A table made of files

You will open a depot of your own, count the visits to it, and make a table out of files so that nobody ever sees half a change. In Part C you pretend that your computer has been stolen, and get your project back.

Time: about 1 hour. You need the environment of Lab 23. For Part C you need your project as Chapter 28 left it. The second reading also needs `boto3` and an internet connection.

> **Synthetic data.** The trades and the clients are made up by a formula, in `make_trades.py`. They are the same as in Lab 28.

## What is here

| File | What it holds |
| --- | --- |
| `depot.py` | A small object store. It speaks the most important words of Amazon's S3, and answers only your own computer |
| `visitor.py` | Goes to the depot for the other programs, and counts the visits |
| `make_trades.py` | 200,000 trades from January to March 2026, the same ones every time |
| `january.py` | January, counted twice, or not at all |
| `thousand.py`, `lake.py` | A thousand small things or one large one, and a report over 315 files or three |
| `stock_book.py`, `books.py` | A table made of files, and January once more |
| `two_keepers.py` | Two people want to write the same page |
| `rules.py` | A rule that is written down and not checked |
| `rename.py`, `torn.py` | Two things that a depot cannot do |
| `other_tools.py` | For the second reading: Amazon's library and DuckDB, sent to your depot |
| `tests/` | One free name and twelve who want it. A reader who looks on while files are exchanged |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and one way to write it |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch29` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch29
source ../ch23/.venv/bin/activate
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

You need two terminals. In the second one, open the depot and leave it open:

```
python3 depot.py work/depot
```

It is at `http://127.0.0.1:8929`. If something else is using that port, open it at another one with `python3 depot.py work/depot 8930`, and tell the other programs with `export DEPOT=http://127.0.0.1:8930`.

**This depot has no password and no lock.** It answers only your own computer. Do not open it to a network, and keep nothing in it that you cannot make again, except as Part C does.

## Part A. Prove that your computer agrees with the book

Close your own depot first, with Ctrl+C. The script opens one, at the same port.

```
python -m pip install boto3==1.45.8
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes one to three minutes, and about 40 megabytes on your disk. Without `boto3` or without the internet, only the last section is different.

## Part B. Questions of your own

Answer the three questions in the chapter.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 28 left it, with everything committed on `main`, a second terminal, and a memory stick, or a folder that stands for one |
| **Folder** | `~/naija-markets`, and for the rehearsal an empty folder, `~/new-computer` |
| **Environment** | The project's own, and the first lines below switch it on. For the rehearsal you make a new one, so that nothing is borrowed from the old computer |
| **Should match the book** | The three fingerprints are the same on both sides, `157 passed`, and the code 0 from the last `check` |
| **May differ** | The number of files and of bytes, and the fingerprints themselves. `check` also names what is only on this computer, and that is your own work |
| **If it goes wrong** | Your project does not change while you rehearse. Delete `~/new-computer`, and begin the rehearsal again |
| **If you skipped Lab 28** | `labs/project/README.md` gives you the project as it stood at the end of Lab 28 |

You need a memory stick, or a folder that stands for one. A folder on the same computer is good for practice, and it is no second copy.

Go to your project, switch its environment on, make a branch, and bring in the new files.

```
LAB=~/the-data-engineering-path-labs/labs/ch29
cd ~/naija-markets
source .venv/bin/activate
git switch -c second-copy
cp $LAB/{depot,visitor,stock_book}.py $LAB/project/{second_copy,publish}.py src/
cp $LAB/project/test_second_copy.py tests/
python -m pytest -q tests/test_second_copy.py
git add src tests
git commit -m "Keep a second copy of raw/ in a depot"
```

Commit before you send. The history goes along as it is at that moment.

Copy `src/depot.py` to the stick. If you have none, a folder stands for it:

```
mkdir -p ~/stick
cp src/depot.py ~/stick/
```

Open the depot there, in the second terminal, with `python3 ~/stick/depot.py ~/stick/depot`. Then, in the first one:

```
python src/second_copy.py send
python src/second_copy.py check
```

`check` answers three questions. Are the files of `raw/` in the depot as they came? Which commits are only on this computer? Which files are not committed at all? It ends with the code 0 only if nothing is left on any of the three lists. **A good first answer does not make up for the other two.** If you commit on Monday and sent last on Friday, the files may all be there, and Monday's work is not.

Now the trial. It is a rehearsal on the same computer, so borrow nothing from the old project, and not its environment either:

1. Type `deactivate`. Make an empty folder with `mkdir ~/new-computer`, and go there.
2. Fetch the history with `curl`, and clone it, as in the chapter.
3. In the clone, make a new environment: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements-dev.txt`.
4. `python src/land.py check`, which names every file that is not there yet. Then `python src/second_copy.py back`, `bash make_db.sh`, `python src/check_answers.py` and `python -m pytest -q`.
5. `python src/share.py`, and compare the three fingerprints with the ones in your own folder.
6. Type `deactivate`, go back to `~/naija-markets`, and switch its environment on again.

Do not skip this. It is the point of the whole exercise. On a computer that is really new, you would first install Python, Git and `curl`, as in Chapters 6 and 7.

Then bring in two more things, and the pages:

```
cp $LAB/project/{where-it-lives,what-we-ask}.md docs/
python src/publish.py
```

Put *your* places and *your* dates into the pages. Run the tests, commit and merge. Then send once more, and check. The code must be 0:

```
python src/second_copy.py send
python src/second_copy.py check; echo "code: $?"
```

The folder of the rehearsal can go now: `rm -rf ~/new-computer`. Close the depot in the second terminal with Ctrl+C.

**Before you give the stick to anybody:** is there anything in `raw/` about real people? Then the stick has to be encrypted first, or it stays at home. The clients of the book are invented.

## Your own piece

The chapter says what it should do. Write it in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/how_old.py
python $LAB/yours.py mine/how_old.py
```

The program looks at it, and says `works`, or `NOT YET` with a hint. It touches nothing of yours. When it works, keep it:

```
git add mine
git commit -q -m "Write a function that says how old the copy is"
python src/second_copy.py send
```

**Without the project**, write the file anywhere, switch on the environment of Part A, and run `python yours.py` with the path of your file, from this folder. If you are stuck, `sample/how_old.py` is one way to write it.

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
| `Address already in use` | A depot is still open somewhere. Find its window, and press Ctrl+C |
| `Connection refused` | No depot is open. Open it in the second terminal |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Close the depot with Ctrl+C. Delete the folder `work` in *this* lab. Do not delete the stick's depot.
