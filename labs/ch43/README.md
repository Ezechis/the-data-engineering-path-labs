# Lab 43 — A month in somebody else's house

"Who has rented forty computers in Oregon?" The firm has moved into a landlord's house, and after Easter there is a bill. In this lab you read the meter's book, and find out which card had opened which door. You make a key that is good for an hour, and try to forge it. You add up what goes out through the door, and hold what has left the country against a list. And you ask of your own rules whether anybody would notice if they were wrong.

Time: about 1 hour. You need the environment of Lab 23. **You need no account anywhere, no card and no internet.** For Part C you need your project as Chapter 42 left it.

> **Synthetic data.** The firm, its people, its month, its prices and its rate of the dollar are invented. The kinds of prices, the language of the rights and the names of the regions are Amazon's. Nothing in this lab talks to Amazon.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Puts everything back to Tuesday morning, 30 March 2027 |
| `make_month.py` | Plays the meter: every hour of every rented thing, from 4 to 30 March |
| `first/` | The cards, the doors and the rights as they were that morning. `begin.sh` copies them here |
| `rights.py` | What may each card do? `all`, `why`, and `compare` with what was meant |
| `keys.py` | Lends out a card for an hour, opens a key, asks at a door, and tries a forgery |
| `far.py` | How long a signal needs to Cape Town and back |
| `prove.py` | Spoils each line of each card once, and counts how often `compare` notices |
| `where.csv`, `left_the_country.csv` | All depots that there are, and those that somebody has written down |
| `better/` | The evening's card without the star, and eighteen doors in place of ten |
| `sample/` | The questions of the chapter, and two of "your own pieces", one that is not good enough |
| `answers/` | What the worked answers and "Break it on purpose" use |
| `yours.py` | Looks at your own piece |
| `tests/` | Small cards, small keys and a small month whose answers one can see at a glance |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | DuckDB and pytest, which you have from Lab 23 |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you do not have it, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch43` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Nothing in this lab, except how long it takes |

```
cd labs/ch43
source ../ch23/.venv/bin/activate
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

You change files in `rights/`, and the three lists `cards.csv`, `doors.csv` and `meant.csv`. Whenever you are not sure what is in there, `bash begin.sh` puts everything back, and you go on from the section where you are. The book's own files in `first/` never change.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes from one to three minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. Begin with `bash begin.sh`. For the first one you need a new file and a new line:

```
cp rights/reader.json rights/visitor.json
nano rights/visitor.json
nano cards.csv
python rights.py why visitor "read what is shared"
```

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 42 left it, with everything committed on `main`. Ada's last commit there is called *Say whose every table is, and who reads it*, and `git log --oneline -1` shows yours. Beside it, your second copy in `~/stick/depot`, from Lab 29. No account anywhere |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The guard runs in a second terminal, and needs none |
| **Should match the book** | The table of cards, and every sentence that begins with `REFUSED` |
| **May differ** | The codes of the commits, how many files the second copy has, and the last three lines of the visitors' book |
| **If it goes wrong** | The guard only stands in front of the depot. The files in `~/stick/depot` are the same with it and without it, and nobody has a card for deleting. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 42** | `labs/project/README.md` gives you the project as it stood at the end of Lab 42, with the stick beside it |

@@BEFORE@@

A card for each program, a guard who reads the cards, and two pages:

```
LAB=~/the-data-engineering-path-labs/labs/ch43
cd ~/naija-markets
source .venv/bin/activate
git switch -c cards
cp -r $LAB/project/rights .
cp $LAB/project/{rights,guard,visitor}.py src/
cp $LAB/project/test_{rights,guard}.py tests/
cp $LAB/project/{where-it-lives,if-we-rent}.md docs/
cp $LAB/project/README.md .
```

(If you have written something of your own into the project's `README.md` or `docs/where-it-lives.md`, copy it to another folder first, and put it back afterwards.)

See what each card may do, and whether that is what we meant:

```
cat rights/branch.json
python src/rights.py all
python src/rights.py compare
python -m pytest -q tests/test_rights.py tests/test_guard.py tests/test_second_copy.py
```

Put the guard on the stick. Then open a **second terminal**, and let the guard stand in front of the depot:

```
cp -r src/{depot,guard,rights}.py rights ~/stick/
```

```
python3 ~/stick/guard.py ~/stick/depot
```

(On Windows, `python` instead of `python3`.) Back in the first terminal, try it without a key, and then with the sender's:

```
python src/second_copy.py send
export DEPOT_KEY=$(cat ~/stick/sender.key)
python src/second_copy.py send
python src/second_copy.py check
```

Now play the thief, with the sender's key and then with the one of the branch:

```
THING=http://127.0.0.1:8929/naija-second-copy/raw/clients/2026-02-02/1/clients.csv
curl -s -X DELETE -H "Authorization: Bearer $DEPOT_KEY" $THING
export DEPOT_KEY=$(cat ~/stick/branch.key)
python src/publish.py read rates
python src/second_copy.py check
```

The evening's own card, and then put the key away:

```
export DEPOT_KEY=$(cat ~/stick/evening.key)
python src/publish.py
unset DEPOT_KEY
tail -n 3 ~/stick/depot/visitors.txt
```

Last, the commit and the gate. After that, close the depot in the second terminal with Ctrl+C.

```
git status --short
git add README.md docs rights src tests
git commit -m "Give each program a card of its own"
git push shared cards:main
git switch main
git merge cards
git branch -d cards
```

## Your own piece

The chapter says what it should be. Write your files in your project, in the folder `mine/rights43`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine/rights43
cp -r $LAB/sample/parish_hall/* mine/rights43/
nano mine/rights43/cards.csv
nano mine/rights43/doors.csv
nano mine/rights43/meant.csv
nano mine/rights43/rights/caretaker.json
(cd $LAB && python yours.py ~/naija-markets/mine/rights43)
```

**Without the project**, make the folder anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/parish_hall` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named duckdb`, or `duckdb: command not found` | The environment is off. Switch it on, as in the first table |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `No such file or directory: 'cards.csv'`, or `No files found that match the pattern "in/meter.csv"` | `bash begin.sh` has not run yet, or not in this folder |
| `JSONDecodeError` | A comma or a quotation mark is missing in a file of yours in `rights/`, or there is a comma too many before a closing bracket. The message says in which line |
| `compare` says something else than the chapter | A file in `rights/`, or one of the lists, is not as it is in the book at this place. `bash begin.sh`, and go on from the section where you are |
| `python keys.py ask` says that the seal does not fit, and you have changed nothing | A letter was lost when you copied the key. Let `$(cat key.txt)` put it in |
| `diff` prints lines | Look at the first one. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| In Part C: `Connection refused` | The depot is not open. In the second terminal: `python3 ~/stick/guard.py ~/stick/depot` |
| In Part C: `REFUSED … no key, or not one of ours` | `DEPOT_KEY` is empty in this terminal, or the guard has been started again since. Then all keys are new. Type the `export` line again |
| In Part C: `… was good for an hour, and that is over` | Close the guard with Ctrl+C, start it again, and type the `export` line again |
| In Part C: `Address already in use` | A depot is still open in another window, perhaps the one without a guard, from Chapter 29. Close it there with Ctrl+C |
| In Part C: `No such file or directory: …/stick/depot` | Your second copy lies somewhere else, or you have none. `labs/project/README.md` gives you the project as Lab 42 left it, with the stick beside it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| In Part C: the gate says NO | Read the lines under it, as in Lab 39 |

## If you skipped something

- **Lab 23.** Make an environment here, as in the table above. Lab 43 needs nothing else from it.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** The lab of Chapter 44 does not need it, and its Part C does.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`bash begin.sh` puts everything back to the beginning. To take away everything that was made: `rm -r in rights cards.csv doors.csv meant.csv`, the files `key.txt` and `longer.txt`, and the environment, if you made one here: `rm -r .venv`.
