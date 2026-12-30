# Lab 40 — Three months of evenings

"Did anybody trade yesterday?" In the list of the exchange there is a nought behind every company. The list was on time, the foreman is green, and the page has gone to forty-one people. In this lab you play three months of such lists. Eight evenings are wrong, each in a way of its own. You write down what has to be true, put aside what is doubtful, and look twice: at what comes in, and at what goes out.

Time: about 1 hour and 30 minutes. You need the environment of Lab 23. For Part C you need your project as Chapter 39 left it.

> **Synthetic data.** The exchange, its companies, the prices, your firm's trades and all the people are invented.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Puts everything back to the beginning: the lists, the tables beside them, and the database |
| `make_lists.py` | Plays the exchange. `what_was_wrong.csv` says on which evenings it was made to go wrong. Do not look into it too early |
| `last_week.csv` | The prices of the last week of January, as Lab 38 has them |
| `load.sql` | Puts the lists into the database, just as they came |
| `checks/` | Eight questions about an evening, one file for each |
| `unusual/` | One more, which has worked out for itself what is normal |
| `look.py` | Asks the questions, about one evening or about all of them |
| `let_in.py` | Decides what becomes of a list: let in, put aside, or held back |
| `asked.csv` | What the exchange answered on the telephone |
| `account.sql` | Where is every row that ever came? |
| `before_after.py` | A page, looked at before it is made, after it is made, both, or not at all |
| `people.py` | The same person, twice. For the second reading |
| `any_good.py` | How often is a check right, and what does it miss? For the second reading |
| `answers/` | Two checks for the questions in the chapter |
| `tests/` | Small lists with one accident in each |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two answers, one that is not good enough |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | DuckDB and pytest. You have both from Lab 23 |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23, and nothing more. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch40` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Nothing in this lab, except how long it takes |

```
cd labs/ch40
source ../ch23/.venv/bin/activate
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

The sections build on each other: section 40.5 adds a holiday, and section 40.10 brings better lists. If something has gone wrong, `bash begin.sh` puts everything back to the beginning of section 40.1. Then type the few commands of the sections before yours again. They take seconds.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes from one to four minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. Begin with `bash begin.sh`. For the second one, do not change `let_in.py` itself. Make a copy with another limit in it:

```
sed "s/^MOST_ASIDE = 2 /MOST_ASIDE = 0 /" let_in.py > strict.py
python strict.py all
```

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 39 left it, with everything committed on `main`. Ada's last commit there is called *Ask the same four questions of every change*, and `git log --oneline -1` shows yours. Beside it, `~/office` from Lab 34 and the ten lists in `~/exchange` from Labs 37 and 38 |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own |
| **Should match the book** | What `look.py` finds, and that the half list is held back with exit code 1 |
| **May differ** | The codes of the commits, and the minutes. The gate takes as long as in Lab 39 |
| **If it goes wrong** | The lists in `raw/` stay as they came, so you can take one in again. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 39** | `labs/project/README.md` gives you the project as it stood at the end of Lab 39, with the office and the exchange beside it |

Seven questions about an evening, a program that asks them, and one step more for the foreman:

```
LAB=~/the-data-engineering-path-labs/labs/ch40
cd ~/naija-markets
source .venv/bin/activate
git switch -c look-first
mkdir -p checks/evening
cp $LAB/project/evening/*.sql checks/evening/
cp $LAB/project/{look,market}.py src/
cp $LAB/project/{evening,test_evening}.py flow/
cp $LAB/project/{test_look,test_market}.py tests/
cp $LAB/project/{looking,evening,market}.md $LAB/project/put-aside.csv docs/
cp $LAB/project/README.md .
python src/look.py all
```

(If you have written something of your own into the project's `README.md` or into one of the three pages in `docs/`, copy it to another folder first, and put it back afterwards.)

One line of 20 January was put aside, and nobody has asked about it:

```
python src/market.py take ~/exchange/2027-01-20.csv
python src/look.py all
grep "^070840014" ~/exchange/2027-01-20.csv
echo '2027-01-20,070840014,Ada,"400, says the exchange. It was an order, and not a deal"' >> docs/put-aside.csv
python src/look.py all
```

Then an evening on which the exchange's list breaks off in the middle:

```
cp $LAB/project/saved.csv ~/office/data/
(cd ~/office && python office.py until "2027-02-01 17:00")
python $LAB/../ch37/exchange.py 2027-02-01 1 ~/exchange/2027-02-01.csv
head -n 120001 ~/exchange/2027-02-01.csv > work/half.csv
bash ask_office.sh
bash night.sh 2027-02-01
python src/market.py take work/half.csv
python src/look.py 2027-02-01; echo "exit code $?"
```

And the same evening, when the whole list has come:

```
python src/market.py take ~/exchange/2027-02-01.csv
python src/look.py 2027-02-01; echo "exit code $?"
python src/market.py ours | tail -n 1
```

Last, the foreman's own tests, the commit, the gate, and a name for the new version:

```
bash flow/foreman.sh test
git status --short
git add README.md checks docs flow raw src tests
git commit -m "Look at an evening before anybody uses it"
git push shared look-first:main
git switch main
git merge look-first
git branch -d look-first
git tag 2027-02-03
git push shared 2027-02-03
```

## Your own piece

The chapter says what it should be. Write your file and your checks in your project, in the folder `mine/checks40`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine/checks40
cp $LAB/sample/cash_book/1_nothing_blank.sql mine/checks40/
nano mine/checks40/mine.csv
nano mine/checks40/1_nothing_blank.sql
(cd $LAB && python yours.py ~/naija-markets/mine/checks40)
```

**Without the project**, make the folder anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/cash_book` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named duckdb`, or `duckdb: command not found` | The environment is off. Switch it on, as in the first table |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Table with name came does not exist`, or `cannot open file "lists/…"` | `bash begin.sh` has not run yet, or not in this folder |
| `database is locked`, or `Conflicting lock is held` | The database is still open in another window. Close DuckDB there |
| One evening too many has no list | The holiday of 28 December is missing in `holidays.csv`. Section 40.5 adds it. After that, `duckdb lists.duckdb < load.sql` |
| `let_in.py` holds back 13 November, or 9 December | The eighth check still says "hold back" from "Break it on purpose". The last command there puts it right |
| In Part C: `No such file or directory: …/office/office.py` | Your office is not there. `labs/project/README.md` gives you the project as Lab 39 left it, with the office and the exchange beside it |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| In Part C: the gate says NO | Read the lines under it, as in Lab 39. Whatever is missing there is missing in the commit |

## If you skipped something

- **Lab 23.** Make an environment here, as in the table above. Lab 40 needs nothing else from it.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** The labs of Chapters 41 and 42 do not need it, and their Parts C do.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`bash begin.sh` puts the lists and the database back to the beginning. To take away everything that was made: `rm -r lists sent_again lists.duckdb`, and the environment, if you made one here: `rm -r .venv`.
