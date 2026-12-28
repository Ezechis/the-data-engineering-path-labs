# Lab 27 — A book that survives the light

You will save balances in a way that loses half of them, and then build a small storage engine that loses none. You will cut it off at every byte to prove it. Then you will look at DuckDB's own diary. In Part C your project learns never to write over its only good copy.

Time: about 1 hour. You need the environment of Lab 23, and nothing new. For Part C you need your project as Chapter 26 left it.

> **Synthetic data.** The clients and their balances are made up by a formula, in `changes.py`.

## What is here

| File | What it holds |
| --- | --- |
| `changes.py` | 20,000 changes of 2,000 balances, the same ones every time |
| `whole_file.py` | Saves the whole file again, and loses the light in the middle |
| `book.py`, `try_book.py` | The storage engine: a book, a tab for each client, a check number in each line |
| `cut.py`, `power.py`, `stations.py` | The accidents: cut at every byte, kill the program, and see where a line is |
| `tidy.py`, `history.py` | A new book with only the last lines, and what is lost by it |
| `sorted_books.py` | The first family of engines: collect, sort, write, merge |
| `pages.py` | The second family: pages, with a diary beside them |
| `duck_diary.py` | DuckDB's own diary, cut off in several places |
| `compare.py` | The same changes, saved in four ways |
| `break_it.py`, `bloom.py`, `commits.py` | For "Break it on purpose" and the second reading |
| `tests/` | The light goes at every place, and nothing that was confirmed is lost |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch27` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch27
source ../ch23/.venv/bin/activate
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes between one and three minutes, because the programs really wait for the disk.

## Part B. Questions of your own

Answer the three questions in the chapter. For the first one there is `history.py`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 26 left it, with everything committed on `main`. Ada's last commit there is called *Say what we ask of the project, and measure it*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | 118 prices after each of the three accidents, and `145 passed` |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | `git restore sql/prices.sql` takes back the mistake that you make on purpose. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 26** | `labs/project/README.md` gives you the project as it stood at the end of Lab 26 |

Go to your project, switch its environment on, make a branch, and bring in the new files.

```
LAB=~/the-data-engineering-path-labs/labs/ch27
cd ~/naija-markets
source .venv/bin/activate
git switch -c safe-writes
cp $LAB/project/make_db.sh .
cp $LAB/project/{safely,land,check_answers}.py src/
cp $LAB/project/test_safely.py tests/
bash make_db.sh
python src/land.py check
```

If you have changed `make_db.sh`, `land.py` or `check_answers.py` yourself, do not copy them. Compare them with `diff`, and carry the few new lines over.

Then try the accidents.

1. **A typing mistake.** Write `CREATE TABEL` in `sql/prices.sql`, and run `bash make_db.sh`. It stops, and the old database still has its 118 prices. `git restore sql/prices.sql` takes the mistake back.
2. **A missing file.** Do this one in a throwaway copy, as the chapter does: copy the project to `~/throwaway`, delete `sql/prices.sql` *there*, and run `bash make_db.sh`. It names the file, and builds nothing.
3. **A good build.** Back in your project, run `bash make_db.sh` once more, and look at `work/`. `markets.duckdb` is there, `new.duckdb` is not, and nothing ends with `.wal`.

Run the tests, commit and merge.

**One thing is left out.** After a file has got its new name, careful programs also send the *folder* to the disk, because the name is written there. Windows does not allow that, so `safely.py` does not do it. The worst that can happen is that the light goes and the new name is not there yet. Then the old file still counts, and nothing is half.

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
| `MISSING: sql/….sql. Nothing was built` | A file of your project is not there. `git status` names it, and `git restore` brings it back |
| `ERROR: work/markets.duckdb was not replaced` | Another window has the database open. Type `.quit` there, and run `bash make_db.sh` again. The old one is unharmed |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete the folder `work` in *this* lab.
