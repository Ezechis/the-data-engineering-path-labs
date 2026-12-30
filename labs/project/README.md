# Your project: begin a step again, or catch up

From Chapter 6 on, each chapter adds a step to one project in `~/naija-markets`. Two things can happen on the way. A step goes wrong, or you have left some out. This page is for both.

## Begin a step again

Every step is done on a branch, so what you had before is safe on `main`. Go to the project and look first:

```
cd ~/naija-markets
git status --short
git branch
```

`git status` lists every file that you have changed and not committed. If there is something of your own among them that you want to keep, copy it to another folder now.

Then go back to `main`, and take the unfinished branch away. This is for a branch called `tables`. Put in the name that `git branch` shows:

```
git stash -u
git switch main
git branch -D tables
```

- **`git stash -u`** puts your changes aside, new files too. They are not lost. `git stash pop` brings them back. If it says `No local changes to save`, that is fine.
- **`git branch -D`** throws the branch away, with the commits that are only there.

**In Lab 25, do something else first.** That step moves your old folders to `came` and `work-before`, and `git stash -u` would put them aside too. Its README, under "When something goes wrong", shows how to move them back.

`raw/` and `work/` are not in Git, so nothing in them has changed. From Chapter 13 on, `bash make_db.sh` makes the database new. Now begin the step again with its first command.

**If you have already merged the step into `main`**, do not take it out. Correct it with a new commit, or undo it with `git revert`, as in section 7.6.

## Catch up

You have skipped a lab, or several. You can get the project as it stood at the end of any lab from 7 to 42, and go on from there. It is Ada's project, exactly as it was recorded for the book, with every commit.

If you have a project already, give it another name first. Nothing in it is lost:

```
mv ~/naija-markets ~/naija-markets-mine
```

Then say after which lab you want to begin. This gives you what you need for Lab 15:

```
bash ~/the-data-engineering-path-labs/labs/project/start_after.sh 14
```

It takes a few minutes, and does what you would have done by hand:

1. It copies the programs and pages, with their history, out of `naija-markets.bundle`. A **bundle** is a whole Git repository in one file.
2. It fills `raw/` and `work/`. The invented files come from the labs. For the two real lists it asks the Central Bank of Nigeria, once. The longer one is about 8 MB. If the bank does not answer, you get a short saved list, and it tells you so. From Lab 34 on, it also makes the office in `~/office`, if there is none, and asks it every evening up to the last day of that lab. (Lab 41 asks for two weeks at once, and so does the script.) If you have an office already, only its clock is set. From Lab 37 on, it makes the exchange's lists in `~/exchange` as well, some 85 MB for a week.
3. It makes an environment, and installs what the project needs. From Lab 36 on, that includes dbt, some 100 MB, and it takes ten minutes or more. From Lab 38 on, the foreman gets an environment of its own, another 45 MB.
4. It makes the database.
5. It runs the tests, and they must all pass.
6. From Lab 39 on, it makes the shared copy with its gate in `~/shared`, if there is none.

The foreman's diary is not copied. So when you begin it for the first time, it does the evenings from 25 January on once more. That takes some minutes, and does no harm.

It never writes into a project that is there already. If you want the project somewhere else, name the folder at the end: `bash start_after.sh 14 ~/trial`.

| You want to do | Type |
| --- | --- |
| Lab 8 | `start_after.sh 7` |
| Any later lab | The number of the lab before it |
| Compare your project with Ada's | `start_after.sh 14 ~/ada`, and then `diff -r ~/naija-markets/sql ~/ada/sql` |

## What must match, and what may differ

- **The programs, the pages and the tests** are the same for everybody, and so are the names of the commits.
- **The number of real rates and months** depends on the day on which you ask the bank. With the saved lists it is far smaller than in the book.
- **The reports on January 2026** are the same with all of them, unless the bank has corrected a rate of that month.
- **The pages in `docs/`** say what Ada decided, with her dates. Read them, and make them yours.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `… is there already, and nothing was changed` | Give the old folder another name, as above |
| `not found in upstream` or `not a bundle` | Your copy of the lab files is old or not complete. `cd ~/the-data-engineering-path-labs`, and `git pull` |
| `ensurepip is not available` | `sudo apt install -y python3-venv`. Then delete the new folder, and begin again |
| It stopped in the middle | Delete the folder that it has made, `rm -rf ~/naija-markets`, and run it again. Do that only if your own project has another name |
| `gave up after 4 tries` | The bank did not answer. The script goes on with the saved list |

## Where the data comes from

The clients, companies, trades, orders and price lists are invented. The exchange rates and the inflation figures are real. The Central Bank of Nigeria publishes them on its website, and the National Bureau of Statistics works the inflation figures out. The licence of this repository covers the programs and the invented data, and not the bank's page.
