# Lab 42 — Two weeks at the firm

"Where has my report gone?" Ada has given a column a better name. She has changed every table that used it, and compared all the numbers. On Friday at eight somebody rings whom she has never heard of. In this lab you find out what a table is made of, and who gets something out of it, by reading the SQL and never the data. You hold what the exchange sends against what was agreed. And you give the column its better name once more, and this time nobody notices.

Time: about 1 hour and 15 minutes. You need the environment of Lab 23, and two small libraries more. For Part C you need your project as Chapter 41 left it.

> **Synthetic data.** The firm, its people, its lists, its rates, its prices and every question that somebody has asked are invented. The sender of the lists is no real exchange.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Puts everything back to Thursday evening |
| `make_firm.py` | Plays the firm from 15 to 26 February 2027: its lists, five deliveries of the exchange, and the book of questions |
| `first/` | The seven recipes and the labels as they are on Thursday evening. `begin.sh` copies them to `tables/` and `labels.yml` |
| `build.py` | Makes all tables beside the old ones, says what is different, and swaps them. With `--agreed` it looks first at what was promised |
| `recipes.py` | Takes the recipes apart. Nothing is run there |
| `lineage.py` | Answers: made of what, goes into what, asked by whom |
| `catalogue.py` | One page for each table, a search, and what nobody has written down yet |
| `contract.py` | Holds a delivery against an agreement, and a new agreement against an old one |
| `prove.py` | Changes every column for real, and compares with what the recipes had said |
| `contracts/` | Four versions of the agreement with the exchange, and ours with Mr Adeniyi |
| `better_name/`, `both_names/` | The new name in one step, and in two |
| `drawer/` | Mr Adeniyi's question |
| `sample/` | Two of "your own pieces", one that is not good enough |
| `answers/` | What the worked answers and "Break it on purpose" use |
| `yours.py` | Looks at your own piece |
| `tests/` | Small recipes and small agreements whose answers one can see at a glance |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | DuckDB and pytest, which you have from Lab 23, and sqlglot and PyYAML |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23, and the internet once, for two small libraries. If you have no such environment, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch42` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Nothing in this lab, except how long it takes |

```
cd labs/ch42
source ../ch23/.venv/bin/activate
python -m pip install -r requirements.txt
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

You change files in `tables/` in this lab. Whenever you are not sure what is in there, `bash begin.sh` puts everything back, and you go on from the section where you are. The book's own files in `first/` never change.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes from two to six minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. Begin with `bash begin.sh`. For the second one you need an agreement of your own:

```
mkdir -p mine
cp contracts/exchange_list-1.0.0.yaml mine/next.yaml
nano mine/next.yaml
python contract.py compare contracts/exchange_list-1.0.0.yaml mine/next.yaml
```

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 41 left it, with everything committed on `main`. Ada's last commit there is called *Ring when it matters, and say it once*, and `git log --oneline -1` shows yours. Beside it, the exchange's lists in `~/exchange`, from Lab 37 on. And the internet once, for a small library |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own |
| **Should match the book** | Who hangs on `rate_once.central`, and the two refusals |
| **May differ** | The codes of the commits. If you have reports or tables of your own, they are in your catalogue as well, and the counts are higher |
| **If it goes wrong** | `whose.py` never touches the database, so you can ask it at any time. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 41** | `labs/project/README.md` gives you the project as it stood at the end of Lab 41, with the office and the exchange beside it |

A program that says who hangs on what, two agreements, and two short lists that only a person can write:

```
LAB=~/the-data-engineering-path-labs/labs/ch42
cd ~/naija-markets
source .venv/bin/activate
git switch -c whose
cp $LAB/project/{whose,market,share}.py src/
cp $LAB/project/test_{whose,market,share}.py tests/
mkdir contracts
cp $LAB/project/{exchange_list,for_others}.json contracts/
cp $LAB/project/{who-answers,who-reads}.csv $LAB/project/{market,layout}.md docs/
cp $LAB/project/{README.md,requirements-dev.txt} .
python -m pip install -q -r requirements-dev.txt
```

(If you have written something of your own into the project's `README.md`, `docs/market.md` or `docs/layout.md`, copy it to another folder first, and put it back afterwards.)

Ask who hangs on a column, and let the page about all tables be written:

```
python src/whose.py whom rate_once.central
python src/whose.py page
sed -n '/^## `trades`/,/^- Columns/p' docs/catalogue.md
```

Let the exchange give a column another name. Then do the same to somebody else:

```
sed '1s/price_ngn/price/' ~/exchange/2027-02-01.csv > work/another_name.csv
python src/market.py take work/another_name.csv
python src/market.py take ~/exchange/2027-02-01.csv
sed -i 's/currency, central FROM/currency, central AS naira FROM/' src/share.py
python src/share.py
sed -i 's/central AS naira FROM/central FROM/' src/share.py
python src/share.py
```

(On a Mac, `sed -i` wants an empty word behind it: `sed -i '' 's/…/…/' src/share.py`.)

Somebody else answers for the holidays. Write it down, and see who notices:

```
sed -i 's/^public_holidays,.*/public_holidays,"Mrs Akpan, front desk"/' docs/who-answers.csv
python -m pytest -q --tb=line tests/test_whose.py | grep "python src"
python src/whose.py page
python -m pytest -q --tb=line tests/test_whose.py | tail -n 3
```

Last, the commit and the gate:

```
git status --short
git add README.md contracts docs requirements-dev.txt src tests
git commit -m "Say whose every table is, and who reads it"
git push shared whose:main
git switch main
git merge whose
git branch -d whose
```

## Your own piece

The chapter says what it should be. Write your four files in your project, in the folder `mine/contract42`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine/contract42
cp $LAB/sample/savings_club/* mine/contract42/
nano mine/contract42/contract.yaml
nano mine/contract42/good.csv
nano mine/contract42/bad.csv
nano mine/contract42/next.yaml
(cd $LAB && python yours.py ~/naija-markets/mine/contract42)
```

**Without the project**, make the folder anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/savings_club` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named sqlglot`, or `No module named yaml` | `python -m pip install -r requirements.txt`, with the environment on |
| `No module named duckdb`, or `duckdb: command not found` | The environment is off. Switch it on, as in the first table |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `No such file or directory: 'tables'`, or `'asked.csv'` | `bash begin.sh` has not run yet, or not in this folder |
| `Referenced column "rate" not found`, and the chapter shows numbers | `tables/dollar.sql` is still the one from section 42.1. `bash begin.sh`, and go on from the section where you are |
| `database is locked`, or `Conflicting lock is held` | The database is still open in another window. Close DuckDB there |
| `ParserError` or `ScannerError` from `yaml` | A line in your own agreement begins in the wrong column, or a sentence with a colon in it has no quotation marks around it. The message says which line |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| In Part C: `… is not in docs/who-answers.csv` | You have a table that Ada does not have. Good: write a line for it in `docs/who-answers.csv`, and one in `docs/tables.md`, and let the page be written again |
| In Part C: `No such file or directory: …/exchange/2027-02-01.csv` | The exchange's lists are not there. `labs/project/README.md` gives you the project as Lab 41 left it, with the office and the exchange beside it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| In Part C: the gate says NO | Read the lines under it, as in Lab 39. If it is `python src/whose.py page`, you have changed a table or a list after the page was written |

## If you skipped something

- **Lab 23.** Make an environment here, as in the table above. Lab 42 needs nothing else from it.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** The lab of Chapter 43 does not need it, and its Part C does.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`bash begin.sh` puts everything back to the beginning. To take away everything that was made: `rm -r in deliveries firm.duckdb asked.csv asked_in_march.csv`, and the environment, if you made one here: `rm -r .venv`.
