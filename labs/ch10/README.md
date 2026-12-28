# Lab 10 — Fetch it, all of it, or nothing

You will ask a badly behaved publisher for files, write down what each answer means, and end by fetching a real day's exchange rates from the Central Bank of Nigeria into your project.

Time: about 2 hours. You need the internet for Part C only.

> **Synthetic data.** The rates in `source/` and the people are invented for teaching. The rates you fetch in Part C are real.

## What is here

| File | What it holds |
| --- | --- |
| `publisher.py` | The publisher. It runs on your own computer, and misbehaves when you ask it to |
| `source/` | The three days of rates that it publishes |
| `night.sh` | The program from the back office. Section 10.1. Do not copy it |
| `fetcher/` | The package: `settings.py`, `download.py`, `__main__.py`, `__init__.py` |
| `cbn_day.py` | Fetches the Central Bank's list, and picks out one day |
| `stop_halfway.py` | Saves a file in two ways, and stops dead in the middle |
| `crowd.py` | A thousand programs that all try again. Second reading A |
| `tests/` | Eighteen tests |
| `answers/` | One way to do Part B |
| `project/` | The example settings file for Part C. Its name begins with a dot, so `ls -a` shows it |
| `prompts/`, `play.py` | The sessions at Python's prompt, and the program that types them |
| `requirements.txt` | The libraries this lab needs, with their versions |
| `break_it.py` | Makes the four mistakes for `commands.sh` |
| `commands.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | What Ada saw on the Central Bank's website, and when she did Part C, on 24 December 2026 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | `curl`, two terminal windows, and the folder `labs/ch09` beside this one. The internet is needed for Part C only |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch10`, in both windows |
| **Environment** | This lab's own, in both windows. The commands are below |
| **Must match the book** | Everything in `expected_output.txt`. The publisher is on your own computer, so it gives everybody the same answers |
| **May differ** | In Part C, the days and the rates. They are real, and the bank's page changes |

If `labs/ch10` is not in your copy of the lab files, bring the copy up to date with `git pull`. Keep `labs/ch09` beside it, because section 10.1 uses its gate.

You need `curl`. `curl --version` tells you whether you have it. If not, type `sudo apt install -y curl`.

Then make this lab's environment. You do the first two of these once:

```
cd ~/the-data-engineering-path-labs/labs/ch10
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**On Git Bash.** Switch the environment on with `source .venv/Scripts/activate`.

## Two windows

Open a second terminal window. Go to the same folder, switch the environment on, and start the publisher:

```
cd ~/the-data-engineering-path-labs/labs/ch10
source .venv/bin/activate
python publisher.py
```

It stays there, and prints a line for every request. Ctrl+C closes it. You type everything else in the first window, and there you begin with this:

```
export SITE=http://127.0.0.1:8765
```

If you close the first window, type that line again in the new one.

The first word of the path tells the publisher how to behave:

| Address | What it does |
| --- | --- |
| `/rates/2025-01-13.csv` | Gives you the file. It has the 13th, 14th and 15th. For any other day it says 404 |
| `/busy/…` | Says 503 twice for each address, and then gives you the file |
| `/cut/…` | Promises the whole file, sends part of it, and hangs up |
| `/slow/…` | Takes three seconds |
| `/closed/…` | Says 403 |
| `/private/…` | Says 401, unless you show the key |
| `/welcome/…` | Says 200, and gives you a page that asks you to sign in |
| `/list` | Gives you a list in the same form as the Central Bank's |
| `/orders` | Takes an order, and hangs up before it answers. Second reading B |

`/busy` counts for as long as the publisher is open. To make it refuse the same day again, close the publisher and start it again.

## Part A — Type the chapter

Read sections 10.1 to 10.11 with both windows open, and type as you go. Then run the tests:

```
python -m pytest -q
```

You should see `18 passed`.

Do the four mistakes of "Break it on purpose" by hand, in nano. After each one, put the files back:

```
git restore fetcher
```

**If you did Part B first, keep your work.** `git restore` throws away every change that you have not committed, and nobody can bring it back. Put your two files outside the lab before you restore anything, and look whether they have arrived:

```
mkdir -p ~/my-answers/ch10
cp fetcher/download.py tests/test_sign_in.py ~/my-answers/ch10/
ls ~/my-answers/ch10
```

## Part B — A page that is not a file

A hotel's sign-in page comes with a 200. The fetcher must not save it. **Write the test first.**

1. Make `tests/test_sign_in.py`. Begin it with these lines:

   ```
   import pytest
   from test_fetcher import MONDAY

   from fetcher import FetchError, Settings, download_day
   ```

2. Write one test. It takes `site` and `tmp_path`, as the others do. Ask `download_day` for `MONDAY` with `Settings(f"{site}/welcome")`, and use `pytest.raises` to say that it must be refused. Then check that `tmp_path` is still empty: `list(tmp_path.iterdir()) == []`.
3. Run the tests. Yours should fail, with `DID NOT RAISE`.
4. Now write the rule, in `download_day`, between fetching and saving. Every file of rates begins with the line `rate_date,currency,buying,central,selling`. The body is bytes, so compare it with bytes: `b"rate_date,…\n"`. If it does not begin like that, raise a `FetchError`.
5. Run the tests again. You should see `19 passed`.

One answer is in `answers/`. Compare it with yours. If all nineteen tests pass, yours is as good.

**Take your rule to the project before you put the lab back.** Part C does that. Then copy your two files to `~/my-answers/ch10`, as in Part A. Only after that, delete your test file from the lab, and type `git restore fetcher`.

## Part C — Your project fetches a real day

| Before you type | |
| --- | --- |
| **You need** | `~/naija-markets` with the package from Lab 9, and the internet |
| **Folder** | `~/naija-markets` |
| **Environment** | The project's. Type `deactivate` to leave the lab's. You switch the project's on below |
| **Should match the book** | `38 passed`, the line of `.gitignore` that covers `.env`, and the names of the thirteen currencies |
| **May differ** | The dates, and so every rate. The number of currencies, if the bank adds one or drops one |
| **If it goes wrong** | You are on a branch, so `main` is safe. The README has a table of messages, and `labs/project/README.md` shows how to begin a step again |
| **If you skipped Lab 9** | `labs/project/README.md` gives you the project as it stood at the end of it |

The session is in `tour_output.txt`. Do it on a branch. First, bring in the fetcher, its tests, and the publisher that the tests use:

```
LAB=~/the-data-engineering-path-labs/labs/ch10
cd ~/naija-markets
git switch -c fetch-rates
cp -r $LAB/fetcher src/
cp $LAB/cbn_day.py src/
cp $LAB/tests/*.py tests/
cp $LAB/answers/download.py src/fetcher/
cp $LAB/answers/test_sign_in.py tests/
cp -r $LAB/publisher.py $LAB/source tests/
cp $LAB/requirements.txt .
cp $LAB/project/.env.example .
```

Install the new libraries, and run all the project's tests, the old ones and the new:

```
source .venv/bin/activate
python -m pip install -q -r requirements.txt
python -m pytest -q
```

You should see `38 passed`: 19 that the project had already, and 19 from this lab. One of those is the test of Part B, and the two lines with `answers` bring it. If you want to keep your own rule, leave them out.

Now the settings. Make your own copy, close it to everybody else, and ask Git whether it will leave it alone:

```
cp .env.example .env
chmod 600 .env
git check-ignore -v .env
```

The last command names the line of `.gitignore` that covers it. If it prints nothing, stop, and add `.env` to `.gitignore` before you do anything else.

Fetch a recent working day. The bank's page lists about a month, so the book's date will be too old for you. Put your own date in both commands:

```
set -a; source .env; set +a
python src/cbn_day.py 2026-12-23
PYTHONPATH=src python -m ratesparser work/cbn_2026-12-23.csv
```

Look at what Git sees. `.env`, `raw/` and `work/` must not be there. Then commit, and merge:

```
git status --short
git add .env.example requirements.txt src tests
git commit -m "Fetch a day of the Central Bank's rates"
git switch main
git merge fetch-rates
git branch -d fetch-rates
```

**If the address no longer works**, find the new one as section 10.11 does: save the page, and look for `url:` in it with `grep`. Write it in `.env`, and in `.env.example` too.

Once a day is enough. It is somebody else's server.

**If the bank does not answer at all**, or you have no internet today, you can still go on. Two real days are saved in Lab 12. Look first with `ls work`, so that you do not write over a day of your own. Then copy them:

```
cp ~/the-data-engineering-path-labs/labs/ch12/project/saved/cbn_2026-12-2*.csv work/
```

They are the finished tables, and not the bank's own page. Lab 25 looks after the bank's pages, in `raw/`, and says what to do without them.

## Check the whole lab

Close the publisher in the other window first. Then, with the environment on, in this folder:

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

On Git Bash, use `diff --strip-trailing-cr my_output.txt expected_output.txt`.

It takes about half a minute, because the waits are real. `commands.sh` works on a copy, so it does not touch your files. If `diff` prints nothing, your computer agrees with the book. These differences are harmless:

- **On Git Bash**, `ls -l .env` shows `-rw-r--r--` and not `-rw-------`. Windows keeps permissions in another way, and Git Bash cannot change them with `chmod`.
- **If you have changed the package**, whatever you changed.

The book's output came from Python 3.12.3 on Ubuntu 24.04. It is identical on 3.11, 3.13 and 3.14.

## Done when

- [ ] `diff` shows nothing, or only the harmless lines above
- [ ] You have seen each of the four mistakes fail, and can say why each test failed
- [ ] Your own test failed first, and then passed
- [ ] Your project has fetched a real day, and `ratesparser` accepts it
- [ ] `git status` in your project does not mention `.env`

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `Address already in use` | A publisher is still open somewhere. Find its window, and press Ctrl+C |
| `pip` stops with `not enough bytes were received`, `Read timed out` or `Connection broken` | The connection broke off. Nothing is damaged. Type the same line again, and once more if need be |
| `gave up after 4 tries: the connection was lost`, at once each time | The publisher is not running. Start it in the other window |
| `RATES_URL is not set` | Switch the settings on: `set -a; source .env; set +a` |
| `No module named requests` | Switch your environment on: `source .venv/bin/activate` |
| `NOT ON THE LIST`, and two dates | The day is a weekend or a holiday, or it is too old. Today's rates come in the evening. Choose a working day between the two dates that the message names |
| `gave up after 4 tries`, when you ask the bank | The bank does not answer, or your internet is off. Try later, or use the two saved days, as at the end of Part C |
| `could not prove who it is` | Read section 10.9. Look at your computer's clock first |
