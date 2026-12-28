# Lab 9 — Python that refuses

You will read a file of exchange rates with a program that keeps money exact and turns away what it cannot trust. You will test it, add a rule of your own, and put it in your project.

Time: about 2 hours.

> **Synthetic data.** The rates and the people are invented for teaching.

## What is here

| File | What it holds |
| --- | --- |
| `quiet_average.py` | The program that never stops. Section 9.1. Do not copy it |
| `ratesparser/` | The package: `model.py`, `parse.py`, `summary.py`, `__main__.py`, `__init__.py` |
| `list_problems.py` | Another program that uses the package |
| `one_rate.py` | What an unhelpful message looks like |
| `tests/` | Eighteen tests |
| `answers/` | One way to do Part B |
| `data/` | A good file, the same file saved by a spreadsheet, and one with six bad rows |
| `prompts/`, `play.py` | The sessions at Python's prompt, and the program that types them |
| `requirements.txt` | The library this lab needs, with its version |
| `pytest.ini` | Tells pytest where the package and the tests are |
| `break_it.py` | Makes the three mistakes for `commands.sh` |
| `commands.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | What Ada saw when she made an environment, and when she did Part C |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | Python 3.11 or later. Nothing from Lab 8 but what you learned there |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch09` |
| **Environment** | This lab's own. The commands are below |
| **Must match the book** | Everything in `expected_output.txt` |
| **May differ** | How long the tests take, and one line in a traceback. "Check the whole lab" has the list |

If `labs/ch09` is not in your copy of the lab files, bring the copy up to date:

```
cd ~/the-data-engineering-path-labs
git pull
```

Then make this lab's environment. You do the first two of these once:

```
cd ~/the-data-engineering-path-labs/labs/ch09
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**In a new terminal, type `source .venv/bin/activate` again.** If Lab 8's environment is still on, type `deactivate` first.

**`python` or `python3`?** With an environment on, both start the same Python on Linux. The book types `python3` until section 9.8 explains environments, and `python` after that.

**On Git Bash.** Type `python` wherever the book says `python3`, and switch the environment on with `source .venv/Scripts/activate`.

## Part A — Type the chapter

Read sections 9.1 to 9.10 with the terminal open, and type as you go. Then run the tests:

```
python -m pytest -q
```

You should see eighteen dots, and `18 passed`.

Do the three mistakes of "Break it on purpose" by hand, in nano. After each one, put the file back:

```
git restore ratesparser/parse.py
```

**If you did Part B first, keep your work.** `git restore` throws away every change that you have not committed, and nobody can bring it back. Put your two files outside the lab before you restore anything, and look whether they have arrived:

```
mkdir -p ~/my-answers/ch09
cp ratesparser/parse.py tests/test_duplicates.py ~/my-answers/ch09/
ls ~/my-answers/ch09
```

## Part B — A rule of your own

A file should not have the same currency twice on one day. **Write the test first.**

1. Make `tests/test_duplicates.py`. Begin it with these lines, which borrow what you need from the other tests:

   ```
   import pytest
   from test_ratesparser import HEADINGS, MONDAY, TUESDAY, write_file

   from ratesparser import RatesError, read_rates
   ```

2. Write one test. Put `MONDAY` in the file twice, and use `pytest.raises` to say that the file must be refused.
3. Run the tests. Yours should fail, with `DID NOT RAISE`.
4. Now write the rule, in `read_rates`. Before the loop, make an empty set. Inside it, look at the date and the currency of each row, together. If the pair is in the set already, raise a `RatesError` that says which line. If it is not, add it.
5. Run the tests again. You should see `19 passed`.

One answer is in `answers/`. Compare it with yours. If all nineteen tests pass, yours is as good.

**Take your rule to the project before you put the lab back.** Part C does that. Then copy your two files to `~/my-answers/ch09`, as in Part A. Only after that, delete your test file from the lab, and type `git restore ratesparser/parse.py`. The mistakes of Part A are counted with the lab's eighteen tests.

## Part C — The package joins your project

| Before you type | |
| --- | --- |
| **You need** | `~/naija-markets` from Labs 7 and 8 |
| **Folder** | `~/naija-markets` |
| **Environment** | Type `deactivate` first, to leave the lab's. The project gets its own, and you make it below |
| **Should match the book** | `19 passed`, and the four averages |
| **May differ** | The codes of the commits, and the seconds that the tests take |
| **If it goes wrong** | You are on a branch, so `main` is safe. `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 8** | `mkdir -p src work`, and copy `cbn_sample.csv` from the lab's `data` into `work` |

The session is in `tour_output.txt`. Do it on a branch.

```
cd ~/naija-markets
git switch -c rates-package
cp -r ~/the-data-engineering-path-labs/labs/ch09/ratesparser src/
cp -r ~/the-data-engineering-path-labs/labs/ch09/tests .
cp ~/the-data-engineering-path-labs/labs/ch09/answers/parse.py src/ratesparser/
cp ~/the-data-engineering-path-labs/labs/ch09/answers/test_duplicates.py tests/
cp ~/the-data-engineering-path-labs/labs/ch09/pytest.ini .
cp ~/the-data-engineering-path-labs/labs/ch09/requirements.txt .
nano pytest.ini
```

In nano, change `pythonpath = .` to `pythonpath = src`. Then give the project an environment, and run the tests in it:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -q -r requirements.txt
python -m pytest -q
PYTHONPATH=src python -m ratesparser work/cbn_sample.csv
```

If you skipped Lab 8, `work/cbn_sample.csv` is not there yet. Copy it: `mkdir -p src work && cp ~/the-data-engineering-path-labs/labs/ch09/data/cbn_sample.csv work/`

Then commit, and merge:

```
git add pytest.ini requirements.txt src/ratesparser tests
git commit -m "Read exchange rates exactly, and refuse bad files"
git switch main
git merge rates-package
git branch -d rates-package
```

You should see `19 passed`: eighteen tests of the book, and the one of Part B. The two lines with `answers` bring the book's version of that rule and its test. **If you wrote your own in Part B and want to keep it**, leave those two lines out. Your rule and your test come along with the first two `cp` lines, and you see 19 as well.

## Check the whole lab

With the environment on, in this folder:

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

On Git Bash, use `diff --strip-trailing-cr my_output.txt expected_output.txt`.

`commands.sh` works on a copy, so it does not touch your files. If `diff` prints nothing, your Python agrees with the book. These differences are harmless:

- **The marks in the one traceback**, in section 9.5. Python 3.13 and later draw `~~~~~~~^^^^^^^` where 3.11 and 3.12 draw `^^^^^^^^^^^^^^`.
- **On Git Bash**, the full path in front of the file name in that traceback.
- **If you have changed the package**, whatever you changed.

The book's output came from Python 3.12.3 on Ubuntu 24.04. It is identical on 3.11, and the same apart from that one line on 3.13 and 3.14.

## Done when

- [ ] `diff` shows nothing, or only the harmless lines above
- [ ] You have seen each of the three mistakes fail, and can say why each test failed
- [ ] Your own test failed first, and then passed
- [ ] In your project, `python -m pytest -q` passes, and the package is on `main`

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `error: externally-managed-environment` | You are using the computer's own Python. Switch your environment on |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `No module named pytest` | The same. `source .venv/bin/activate` |
| `No module named ratesparser` | In the lab, be in `labs/ch09`. In the project, put `PYTHONPATH=src` in front |
| `ensurepip is not available` | `sudo apt install -y python3-venv`, delete `.venv`, and make it again |
| Tests fail that you did not expect | `git status` shows whether you left a mistake in. `git restore ratesparser` |
