# Lab 25 — A door with a book, a paper and a shed

You will put files away exactly as they came, hold them against an agreement, and see what happens when the sender changes something. Behind the door, the same rows are stored in four formats, and you compare them.

Time: about 1 hour 30 minutes. You need Lab 23, which made the environment for this Part. For Part C you need your project as Chapter 24 left it, and once the network.

> **Synthetic data.** Lagoon Brokers, its accounts, its prices and the 400 shares are invented for teaching. In Part C, the two lists from the Central Bank of Nigeria are real, as they were on 26 December 2026.

## What is here

| File | What it holds |
| --- | --- |
| `spreadsheet.py` | Does to a CSV file what a spreadsheet does when you open it and save it |
| `land.py` | Keeps every file as it came, with a register and fingerprints |
| `agree.py` | Holds a file against an agreement, lets it in or refuses it |
| `agreements/` | What was agreed: accounts, prices, and the rules for a company's document |
| `commas.py` | A CSV line cut at the commas, and read by the rules |
| `documents.py` | Holds each document against JSON Schema, and puts aside what breaks it |
| `make_prices.sql` | Writes 200,000 invented prices in four formats, into `big/` |
| `avro_prices.py`, `price.proto` | For the second reading: agreements that travel with the data |
| `data/` | The lists from Lagoon Brokers, day by day, and the companies from Lab 23 |
| `questions.sql`, `break.sql`, `answers.sql` | The SQL of the chapter, step by step |
| `tests/` | What is kept, what is refused, and that nothing is replaced |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | The libraries. It is the file of Lab 23, in case you begin here |
| `tour_output.txt` | Ada's Part C, recorded on 28 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you have none, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch25` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | What is in `tour_output.txt`: your project, your dates, your speed. The table in Part C says which |

```
cd labs/ch25
source ../ch23/.venv/bin/activate
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`, and `python` for `python3`.

Type the commands of the chapter in their order. The SQL reads files that the commands before it have made. For the SQL, start `duckdb` in this folder.

`make_prices.sql` needs about 25 MB in the folder `big`.

**To begin again**, delete the folders `raw`, `work`, `aside` and `big`. The files in `raw` are protected against writing, so your computer may ask you whether you are sure.

## Part A. Prove that your computer agrees with the book

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It works on a copy of this folder. If `diff` prints nothing, every line is the same.

## Part B. Questions of your own

Answer the three questions in the chapter. The SQL is in `answers.sql`, and the agreement for Question 2 is `agreements/accounts_2.json`.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 24 left it, with everything committed on `main`, and the internet once. Ada's last commit there is called *Read the price lists, and refuse what cannot be read*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. Type `deactivate` to leave the lab's, then `cd ~/naija-markets` and `source .venv/bin/activate` |
| **Should match the book** | A copy for each of your files, 118 prices, every report as before, and `122 passed` |
| **May differ** | The number of files and of bytes, because you have fetched other days than Ada |
| **If it goes wrong** | Your old folders are still there, as `came` and `work-before`, until the last step. The README shows how to go back to them |
| **If you skipped Lab 24** | `labs/project/README.md` gives you the project as it stood at the end of Lab 24 |

With the project's environment switched on, make a branch, and bring in the programs and the agreements.

```
LAB=~/the-data-engineering-path-labs/labs/ch25
git switch -c raw-layer
cp $LAB/{land,agree}.py $LAB/project/{fetch_list,cbn_day,check_answers}.py src/
cp -r $LAB/project/agreements .
```

Then move the files. The old folder stays until every report has been checked. For the two lists of the Central Bank, use the day on which *you* fetched them, and the days of your own `cbn_….json` files.

```
mv raw came
python src/land.py keep cbn_history 2026-12-26 came/cbn_history.json
python src/land.py keep cbn_inflation 2026-12-26 came/cbn_inflation.json
for day in 2026-12-22 2026-12-23; do python src/land.py keep cbn_day $day came/cbn_$day.json; done
for name in clients securities trades orders; do python src/land.py keep $name 2026-02-02 came/brokerage/$name.csv; done
for list in came/price_lists/*.csv; do python src/land.py keep price_lists $(basename $list .csv) $list; done
python src/land.py check
python src/land.py compare came
```

`compare` looks at every file in `came`, and says whether `raw/` has a copy of it with the same contents. If it says `NO COPY`, keep that file too.

Ada had 23 files: the two long lists, two single days, four of the brokerage, and 15 price lists. **You may have fewer.** If you used the saved days of Lab 12, there is no `cbn_….json` in `came`, and the line with `cbn_day` finds nothing to keep. Leave it out. You then have 21.

The rest is copying:

```
cp $LAB/project/{load,history,load_inflation}.sql sql/
cp $LAB/project/rates_that_changed.sql checks/
cp $LAB/project/dollar_beside_prices.sql reports/
cp $LAB/project/{make_db,refresh}.sh $LAB/project/README.md .
cp $LAB/project/gitignore .gitignore
cp $LAB/project/reading-rules.md docs/
cp $LAB/project/test_*.py tests/
sed -i 's#raw/cbn_2025-01-15.json#raw/cbn_day/2025-01-15/1/list.json#' tests/test_fetcher.py
git rm -q src/cbn_history.py src/cbn_inflation.py
mv work work-before
bash make_db.sh
cat work/refused.csv
```

Everything in `work/` can be made again now, and this is the proof. The old one waits in `work-before`.

Fetch the inflation list once more, look at the new report, and run the checks and the tests:

```
python src/fetch_list.py cbn_inflation
duckdb work/markets.duckdb < reports/dollar_beside_prices.sql
python src/check_answers.py
python -m pytest -q
```

If all of that is good, delete the two old folders with `rm -rf came work-before`. Then commit and merge.

- **If you have files in `raw/` that Ada does not have**, keep them too, each with a source and a day. `land.py compare came` names the ones that you have forgotten.
- **If you have changed `README.md`, `.gitignore` or `docs/reading-rules.md` yourself**, do not copy over them. Add the new lines to yours.
- **On a Mac**, write `sed -i ''` for `sed -i`.
- **If the Central Bank's list is no longer as agreed**, `make_db.sh` says so and stops. That is what it is for. Look at the list, change the agreement if you agree with the change, and commit it.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `duckdb: command not found`, or `No module named …` | The environment is off. Switch it on, as in the first table. You have to do that in every new window |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `Table with name … already exists` | The database has been made already. Leave DuckDB with `.quit`, delete the lab's `.duckdb` file, and make it again |
| `Could not set lock on file`, or `being used by another process` | The database is open in another window. Type `.quit` there |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it, and `git restore .` in the lab's folder takes that back |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| `NO COPY IN raw/: …` | You have not kept that file yet. Type `python src/land.py keep`, with its source and its day |
| Anything at all, and you want your old folders back | Only while `came` still exists: `chmod -R u+w raw; rm -r raw; mv came raw`. If there is a `work-before` too: `rm -rf work; mv work-before work`. Both folders must be back before you go on with `git stash -u; git switch main`, because Git would put them aside as well |
| `cbn_history.json: REFUSED`, and lines with reasons under it | The publisher has changed the list. Look at what is named, and decide. That is the program's work, and not a fault |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Later chapters explain themselves without it. Before the next Part C, fetch the project from the same place.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

Delete `raw`, `work`, `aside` and `big` in *this* folder. The folder `raw` in your project is another one. Keep that.
