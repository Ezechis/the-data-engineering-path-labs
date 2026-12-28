# Lab 8 — Python from zero

You will type your first Python, read a data file, ask Chapter 5's questions from a program, write five small functions of your own, and put your project's first program in place.

Time: about 2 hours 30 minutes. Take it over several days.

> **Synthetic data.** The rates, the trades and the people are invented for teaching.

## What is here

| File | What it holds |
| --- | --- |
| `prompts/` | The sessions at Python's prompt, one file for each |
| `hello.py`, `read_notes.py`, `average.py` | The scripts of section 8.7 |
| `wrong_key.py`, `broken_indent.py` | Scripts with a mistake in them, on purpose |
| `ask.py`, `same_question.py` | Section 8.9: Python and DuckDB together |
| `my_answers.py` | **Yours to fill in.** Section 8.10 |
| `check.py` | Marks your answers |
| `answers.py` | One way to write them. Try your own first |
| `tally.py` | The program for your project |
| `data/` | Twelve invented rates, the same file with one row missing, and three lines of dealers' notes |
| `requirements.txt` | The library this lab needs, with its version |
| `commands.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `play.py` | Types the sessions in `prompts/` for `commands.sh` |
| `tour_output.txt` | What Ada saw when she did Part C |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | Python 3.11 or later, from Lab 6 |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch08` |
| **Environment** | None before section 8.9, which makes one in this folder |
| **Must match the book** | Everything in `expected_output.txt` |
| **May differ** | The marks under a line in a traceback, and paths in Git Bash. "Check the whole lab" has the list |

You installed Python in Lab 6. Check that it is version 3.11 or later:

```
python3 --version
```

If `labs/ch08` is not in your copy of the lab files, bring the copy up to date:

```
cd ~/the-data-engineering-path-labs
git pull
```

**On Git Bash.** Python is called `python` there, not `python3`. Type `python` wherever the book says `python3`. To switch the environment on in section 8.9, type `source .venv/Scripts/activate`.

## Part A — Type the chapter

Read sections 8.3 to 8.9 with the terminal open, and type as you go. Start Python in this folder:

```
cd ~/the-data-engineering-path-labs/labs/ch08
python3
```

Type `exit()` to leave it. If you make a mistake, read the last line of the message, press the up arrow to bring your line back, and correct it.

Section 8.9 needs DuckDB. You do this once:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The download is about 25 MB. Your prompt now begins with `(.venv)`, and while it does, you type `python` and not `python3`. **Whenever you open a new terminal for this lab, type the second of those three lines again.**

## Part B — Five functions

Open `my_answers.py`, write one function, save it, and check:

```
nano my_answers.py
python check.py
```

Each function has a line that says what it should do. Replace `return None` with your own lines, and keep the four spaces in front. When `check.py` says `9 of 9 checks passed`, you have finished.

If you get stuck for more than twenty minutes on one, look at it in `answers.py`, close that file, and write it again without looking.

## Part C — Your project's first program

| Before you type | |
| --- | --- |
| **You need** | `~/naija-markets` as a Git repository, from Lab 7 |
| **Folder** | `~/naija-markets` |
| **Environment** | None. If your prompt begins with `(.venv)`, that is the lab's. Type `deactivate` |
| **Should match the book** | The five lines that the program prints, and the total of 12 |
| **May differ** | The codes of the commits |
| **If it goes wrong** | You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 7** | The same page gives you a project to go on with |

Do this in your project, on a branch. The session is in `tour_output.txt`.

```
cd ~/naija-markets
git switch -c first-program
mkdir -p src work
cp ~/the-data-engineering-path-labs/labs/ch08/tally.py src/
cp ~/the-data-engineering-path-labs/labs/ch08/data/cbn_sample.csv work/
python3 src/tally.py work/cbn_sample.csv
```

The last line should say `Total            12`. Then commit the program, and merge it:

```
git add src/tally.py
git commit -m "Count the rates for each currency"
git switch main
git merge first-program
git branch -d first-program
```

If you would like your own `tally` in place of the lab's, copy it into the file before you commit.

## Check the whole lab

With the environment switched on, in this folder:

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

On Git Bash, use `diff --strip-trailing-cr my_output.txt expected_output.txt`.

If `diff` prints nothing, your Python agrees with the book. These differences are harmless:

- **The marks under a line in a traceback.** Python 3.13 and later draw `~~~~~^^^^^` in places where 3.11 and 3.12 draw `^^^^^^^^^^`. Five lines are different.
- **The first check of section 8.10**, once you have filled in `my_answers.py`. The book's file is empty, and yours now passes.
- **On Git Bash**, the full path in front of a file name in a traceback.

The book's own output came from Python 3.12.3 on Ubuntu 24.04. It is identical on 3.11, and the same apart from those five lines on 3.13 and 3.14.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `python3: command not found` | On Git Bash, type `python`. Elsewhere, go back to Lab 6, "Part A" |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `The virtual environment was not created successfully because ensurepip is not available` | `sudo apt install -y python3-venv`, delete the folder `.venv`, and make it again |
| `ModuleNotFoundError: No module named 'duckdb'` | The environment is not switched on. `source .venv/bin/activate` |
| `can't open file` | You are in another folder. `cd ~/the-data-engineering-path-labs/labs/ch08` |
| `IndentationError` | Count the spaces. Four for each step in |
| The prompt shows `...` and will not stop | Press Enter on an empty line. If that does not help, press Ctrl+C |
| The prompt shows `>` and not `>>>` | You are still in the shell, with a quotation mark open. Press Ctrl+C |
| Python never finishes | A `while` loop that never ends. Press Ctrl+C |
