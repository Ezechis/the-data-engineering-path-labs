# Lab 45 — What does it cost?

The firm has taken a warehouse on trial, and the bill for April is fifty times what was promised. In this lab you find out who has asked for so much, price the same month in three ways, work out what one evening costs, and build an alarm that hears a jump within the hour. Then you decide: do it or have it done, how to get out again, a table with reasons, and a file in which everything stands that is rented.

Time: about 1 hour. You need the environment of Lab 23, and nothing from the internet. You need no account anywhere. For Part C you need your project as Chapter 44 left it.

> **Synthetic data.** The firm, its people, its April and its offers are invented. `prices.csv` says beside each price where it comes from, and which ones are invented. The real ones were read on 30 December 2026, and they will have changed.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Puts everything back to Wednesday morning, 5 May 2027 |
| `make_april.py` | Makes April: 9,340 questions to a rented warehouse |
| `first/` | What the firm has on that Wednesday: the bill, the hours, the offers, the prices, and what is rented |
| `three_ways.py` | The same month, priced by what is read, by the time it runs, and by contract |
| `jump.py` | An alarm that compares each hour with the dearest one of the week before |
| `choose.py`, `matrix.py` | First what must be so, and then the points. `matrix.py` is from Lab 37 |
| `rent.py`, `rules.py` | Plan and apply, with a landlord made of one small file |
| `better/` | `wanted.toml` after Ada has read it |
| `prove.py` | Holds our sums against the invoice, and tries the alarm out with other numbers |
| `sample/` | The questions of the chapter, and two of "your own pieces", one that is not good enough |
| `answers/` | What the worked answers, "Break it on purpose" and the second reading use |
| `yours.py` | Looks at your own piece |
| `tests/` | Small months, whose sums you can do in your head |
| `project/` | What Part C adds to your project |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | DuckDB and pytest, which you have from Lab 23 |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23. If you do not have it, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch45` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | Only how long it takes |

```
cd labs/ch45
source ../ch23/.venv/bin/activate
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

Most programs here only read. Two of them change something: `rent.py apply` and `rent.py give-back`. They write into `rented.json`, which plays the landlord. `bash begin.sh` puts everything back, as often as you like.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. It takes about a minute.

## Part B. Questions of your own

Answer the three questions in the chapter. For the first one, write your sum down on paper before you look at `answers/more_branches.sql`. For the second one:

```
python three_ways.py --sleep 5
```

Then try prices of your own. Change a number in `prices.csv`, and price April again:

```
nano prices.csv
python three_ways.py
```

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 44 left it, with everything committed on `main`. Ada's last commit there is called *Remember what every evening looked like*, and `git log --oneline -1` shows yours. No account anywhere |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own. The first lines below go to the project and switch it on |
| **Should match the book** | The prices of what we want to rent, and the line with `NO`. In the first table: the hours, the questions and the dollars, as long as you have not changed `rent/numbers.csv` |
| **May differ** | How many gigabytes your second copy has, and the codes of the commits |
| **If it goes wrong** | Both programs only read. Nothing is rented, and nothing can be. You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 44** | `labs/project/README.md` gives you the project as it stood at the end of Lab 44 |

Two programs, a folder with the numbers, tests, and two pages:

```
LAB=~/the-data-engineering-path-labs/labs/ch45
cd ~/naija-markets
source .venv/bin/activate
git switch -c costs
cp $LAB/project/{cost,wish}.py src/
cp $LAB/project/test_cost.py tests/
cp -r $LAB/project/rent .
cp $LAB/project/{if-we-rent,where-it-lives}.md docs/
cp $LAB/project/README.md .
```

(If you have written something of your own into the project's `README.md`, `docs/if-we-rent.md` or `docs/where-it-lives.md`, copy it to another folder first, and put it back afterwards.)

What does a month cost? And may we rent what we would like to?

```
python src/cost.py
python src/wish.py
python -m pytest -q tests/test_cost.py | tail -n 2
```

One test is red, and it should be: nobody has said yes to another country. Take the better file:

```
cp $LAB/project/better/wanted.toml rent/
python src/wish.py
python -m pytest -q tests/test_cost.py
python src/cost.py page
```

Now put your own numbers into `rent/numbers.csv`: how long your evening takes, how many hours you look after the project in a month, and what an hour of yours is worth. Write beside each where it comes from. Then make the page again with `python src/cost.py page`.

Last, the commit and the gate:

```
git status --short
git add README.md docs rent src tests
git commit -q -m "Say what a month costs, and what we may rent"
git push shared costs:main
git switch main
git merge -q costs
git branch -d costs
```

## Your own piece

The chapter says what it should be. Write your files in your project, in the folder `mine/costs45`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine/costs45
cp -r $LAB/sample/water/* mine/costs45/
nano mine/costs45/ways.csv
nano mine/costs45/use.csv
nano mine/costs45/answer.csv
(cd $LAB && python yours.py ~/naija-markets/mine/costs45)
```

`ways.csv` has one line for each way to pay: its name, what it costs every month, what each piece costs, and where the prices come from. `use.csv` has one line for each month, with how many pieces you have used. `answer.csv` has one line: the way that is cheapest now, the other one, the amount at which it turns, and when you will look again.

**Without the project**, make the folder anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/water` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No module named duckdb`, or `duckdb: command not found` | The environment is off. Switch it on, as in the first table |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| `No such file or directory: 'prices.csv'`, or `'in/april.csv'` | `bash begin.sh` comes first |
| `No such file or directory: 'in/april_hours.csv'` | `duckdb < sample/hours.sql` makes it |
| Your dollars are not the book's | You have changed `prices.csv`. `bash begin.sh` puts the book's prices back |
| `python rent.py plan` shows something else than the book | You have applied a plan already, or changed `wanted.toml`. `bash begin.sh` begins again |
| `tomllib.TOMLDecodeError` | There is a slip in `wanted.toml`, and the message names the line. Words stand in quotation marks, numbers and `true` or `false` do not |
| `diff` prints lines | Look at the first one. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| In Part C: `where does this number come from?` | A line in `rent/numbers.csv` has nothing in its last column. Write there how you know it |
| In Part C: `No such file or directory: 'rent/numbers.csv'` | Go to the project's folder first, `cd ~/naija-markets` |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |
| In Part C: the gate says NO | Read the lines under it, as in Lab 39 |

## If you skipped something

- **Lab 23.** Make an environment here, as in the table above. Lab 45 needs nothing else from it.
- **Labs 37 and 43.** You need nothing from them. `matrix.py` is here once more.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** The lab of Chapter 46 does not need it, and its Part C does.
- **The second reading.** Nothing in a first reading needs it. You need not install OpenTofu.

## Tidy up

`bash begin.sh` puts everything back to the beginning. To take away everything that was made: `rm -r in`, then `rm prices.csv offers.csv musts.csv wanted.toml rented.json remembered.json`, and the environment, if you made one here: `rm -r .venv`.
