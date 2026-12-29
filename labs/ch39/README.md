# Lab 39 — The gate

"What have you done to January?" Nothing at all. On Friday somebody changed one number for February, the tests were green, and on Monday every branch had another January. In this lab you do the same, and take it back. Then you put one thing after another between a laptop and the night: tests that can fail, a mistake that has become a test, a clean copy, one command, and a gate that asks everybody.

Time: about 1 hour and 30 minutes. You need the environment of Lab 37. For Part C you need your project as Chapter 38 left it.

> **Synthetic data.** The trades, the branches, the client numbers and the rates are invented.

## What is here

| File | What it holds |
| --- | --- |
| `begin.sh` | Makes three folders, as if they stood on three computers: `ada`, `shared.git` and `night`. With the number of a section, as they are at its beginning |
| `firm/` | The small project that `begin.sh` copies from: what each branch earns in a month |
| `better/` | Tests that you put into the project, one after the other |
| `dated/` | The program in which a rate has a day from which it counts, and the table of the rates |
| `try_to_break.py` | Makes one small mistake at a time, in a copy, and looks whether a test says so |
| `check.sh` | The last commit, on a clean copy, and three questions |
| `gate.sh` | What stands in front of the shared copy |
| `at_the_gate.py` | Five changes, and which of them get in |
| `settled.py`, `sometimes.py` | When is a trade paid? And a test that is red on some days only |
| `website/checks.yml` | The page that makes GitHub ask the same questions |
| `tests/` | The gate, and the rates |
| `project/` | What Part C adds to your project |
| `yours.py`, `sample/` | Your own piece: the program that looks at it, and two answers, one that is not good enough |
| `commands.sh`, `labkit.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `requirements.txt` | pytest, mypy and Ruff. You have all three from Lab 37 |
| `tour_output.txt` | Ada's Part C, as it was recorded |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | The environment of Lab 23 with the libraries of Lab 37, and Git. If you have no such environment, the table at the end of this page shows how to make one here |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch39` |
| **Environment** | `source ../ch23/.venv/bin/activate` |
| **Must match the book** | Everything in `expected_output.txt`, letter for letter. It was the same on Ubuntu 24.04, on Ubuntu 26.04 and in Git Bash |
| **May differ** | The codes of your commits. The script puts crosses in their place |

```
cd labs/ch39
source ../ch23/.venv/bin/activate
bash begin.sh
```

**In Git Bash on Windows**, write `source ../ch23/.venv/Scripts/activate`.

`begin.sh` takes the three folders away and makes them anew, as they were on Friday. Each section goes on from the one before it. So if something has gone wrong in section 39.7, you need not do all of it again. `bash begin.sh 39.7` brings you to the beginning of that section, and then `cd ada`. It knows 39.3, 39.5, 39.6, 39.7 and 39.9.

## Part A. Prove that your computer agrees with the book

The script works on a copy of this folder, so what you have made yourself stays as it is.

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same. The script runs the tests more than sixty times, so it takes from three to eight minutes.

## Part B. Questions of your own

Answer the three questions in the chapter. The first one changes `ada/src/month.py`. `bash begin.sh` takes everything back.

## Part C. Your project

| Before you type | |
| --- | --- |
| **You need** | The project as Lab 38 left it, with everything committed on `main`. Ada's last commit there is called *Let the evening run by itself, and wait for what is not there yet*, and `git log --oneline -1` shows yours |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's own |
| **Should match the book** | Four times yes at the end, and which change is refused |
| **May differ** | The codes of the commits, and the minutes. All the tests are run twice, and on the book's computer that took between five and nine minutes each time |
| **If it goes wrong** | If `check.sh` says NO, read the lines under it. Whatever is missing there is missing in the commit |
| **If you skipped Lab 38** | `labs/project/README.md` gives you the project as it stood at the end of Lab 38 |

One command for four questions, a page for whoever reviews, and one for the way to the night:

```
LAB=~/the-data-engineering-path-labs/labs/ch39
cd ~/naija-markets
source .venv/bin/activate
git switch -c a-gate
mkdir -p .github/workflows
cp $LAB/project/{check,gate}.sh .
cp $LAB/project/{review,release}.md docs/
cp $LAB/project/checks.yml .github/workflows/
cp $LAB/project/README.md .
git add .github README.md check.sh docs gate.sh
git commit -m "Ask the same four questions of every change"
bash check.sh
```

(If you have written something of your own into the project's `README.md` or into `docs/review.md`, copy it to another folder first, and put it back afterwards.)

Then a shared copy, and the gate in front of it. It is called `shared`, and not `origin`, so that it does not get in the way if your project is at GitHub already.

```
mkdir -p ~/shared
git init -q --bare -b main ~/shared/naija-markets.git
git remote add shared ~/shared/naija-markets.git
git push -q shared main
cp check.sh ~/shared/naija-markets.git/hooks/
cp gate.sh ~/shared/naija-markets.git/hooks/pre-receive
chmod +x ~/shared/naija-markets.git/hooks/pre-receive
```

Now something that has to be refused. In nano, in `flow/evening.py`, look for `deps=[database, market]`, and take `database, ` out.

```
git switch -c quicker
nano flow/evening.py
git diff
git commit -a -m "Our part need not wait for the database"
git push shared quicker:main
git switch main
git branch -D quicker
```

And something that gets in, and a name for it:

```
git merge a-gate
git push shared main
git branch -d a-gate
git tag 2027-02-01
git push shared 2027-02-01
```

## Your own piece

The chapter says what it should be. Write your tests in your project, in the folder `mine`, with the project's environment on and `LAB` set as in Part C:

```
mkdir -p mine
nano mine/test_settled.py
python $LAB/yours.py mine/test_settled.py
```

**Without the project**, write the file anywhere, and run `python yours.py` with its path from this folder. If you are stuck, `sample/test_settled.py` is one that passes.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `ruff: command not found`, `No module named mypy` or `No module named pytest` | The environment is off, or the libraries of Lab 37 are not in it. Switch it on, as in the first table, and type `python -m pip install -r requirements.txt` |
| `../ch23/.venv/bin/activate: No such file or directory` | You have not made the environment of Lab 23. Make one here: `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt` |
| Git says something about another branch, or refuses a push, in the lab | `cd` back into `labs/ch39`, and `bash begin.sh 39.5`, with the section in which you are |
| Your push gets in, and it should have been refused | Is the hook there, and can it be started? `ls -l ../shared.git/hooks/pre-receive` has to show an `x` |
| `… is not as section 39.5 left it` | `at_the_gate.py` needs the project with the dated rates, and the gate. `bash begin.sh 39.9` makes both |
| Part C: `switch the environment of the project on first` | `source .venv/bin/activate`, in the project's folder |
| Part C: `NO` and `No such file or directory` | A file is on your desk and not in the commit. `git status --short --ignored` shows it with `??` or `!!` |
| Part C: the third question says `NO`, and names `.venv-dagster` | The foreman's environment is missing. It is made in Lab 38, Part C |
| Part C: `remote shared already exists` | You have begun this step before. `git remote remove shared`, and `rm -rf ~/shared/naija-markets.git` |
| `diff` prints lines | Look at the first one. If it is about a version, `python -m pip install -r requirements.txt` gives you the book's. If it is a file, `git status` shows whether you have changed it. `git restore`, with the name of that file, puts the book's back and **throws your changes away**. So copy the file to another folder first, if there is something of yours in it |
| `cp: cannot stat …` in Part C | `LAB` is not set in this window, or your lab files are somewhere else. Type the `LAB=` line again, and look with `ls $LAB` |
| `a branch named … already exists` | You have begun this step before. `labs/project/README.md` shows how to begin it again |

## If you skipped something

- **An earlier lab.** Parts A and B need nothing from it but the environment.
- **Your project, or some of its steps.** `labs/project/README.md` gives you the project as it stood at the end of any lab from 7 on, and you go on from there.
- **Part C of this lab.** Nothing in Part 9 stops without it. But you will be asked to change your project often, and it is good to have a gate then.
- **The second reading.** Nothing in a first reading needs it.

## Tidy up

`rm -rf ada night shared.git my_output.txt .mypy_cache .ruff_cache`

`bash begin.sh` makes the three folders again. The shared copy of your project, in `~/shared`, stays: later labs may use it.
