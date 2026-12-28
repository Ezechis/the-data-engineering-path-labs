# Lab 7 — Version control as a safety net

You will practise on a small page about exchange rates, see that a password cannot be taken back, and put your own project under version control.

Time: about 2 hours.

> **Synthetic data.** The page in `practice/` and the people in it are invented for teaching.

## What is here

| File | What it holds |
| --- | --- |
| `practice/rates.md` | The page you practise on |
| `commands.sh` | The chapter's session, in order, with fixed names and dates |
| `expected_output.txt` | What that session prints |
| `tour_output.txt` | What Ada saw when she set Git up, and when she did Part B |
| `project-start/` | A front page and a `.gitignore` for your project |
| `check_project.sh` | Checks your project. It replaces the checker from Lab 6 |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | Git 2.32 or later, and the lab files from Lab 6. For Part B, your project from Lab 6 |
| **Folder** | Part A: `~/practice/rate-page`, which you make in section 7.4. Part B: `~/naija-markets` |
| **Environment** | None |
| **Must match the book** | Everything in `expected_output.txt`, codes too, when you run `commands.sh` |
| **May differ** | The codes of your own commits, and Git's wording in other versions |

Git came with Lab 6. Check that you have it, and that it is version 2.32 or later:

```
git --version
```

This chapter's files are in the folder you copied from GitHub in Lab 6. If `labs/ch07` is not there, bring your copy up to date:

```
cd ~/the-data-engineering-path-labs
git pull
```

## Part A — Practise

**1. Type the chapter's commands.** Read sections 7.3 to 7.10 with the terminal open, and type as you go. The practice page lives in `~/practice/rate-page`, well away from your project. Where the book says "In nano", open the file with `nano rates.md`, make the change, and save it with Ctrl+O, Enter and Ctrl+X.

Every commit gets a code, such as `dc37a24`. **Your codes will be different from the book's**, because your name and the time are part of the commit. Where a command has a code in it, use your own. `git log --oneline` lists them.

**2. See that Git behaves as the book says.** This runs the whole session again in a temporary folder, with the book's names and dates:

```
cd ~/the-data-engineering-path-labs/labs/ch07
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same, and so is every code. The expected output was captured on Ubuntu 24.04 with Git 2.43. Git 2.39, 2.53 and 2.56 printed the same.

Newer versions of Git sometimes change the wording of a message. That is harmless. If a *code* is different, something in the file is different: fetch `commands.sh` again.

## Part B — Put your project under version control

| Before you type | |
| --- | --- |
| **You need** | Git, told who you are (section 7.3), and `~/naija-markets` from Lab 6 |
| **Folder** | `~/naija-markets`. Type `pwd` first. `git init` in the wrong folder makes a history of the wrong things |
| **Should match the book** | The five names in the list, and `Your project is in order.` |
| **May differ** | Every code, because your name and the time are part of it. The numbers of lines, if you have filled in more than Ada |
| **If it goes wrong** | `git restore` and the file's name brings back a page that you have committed. If you made the repository in the wrong folder, leave it as it is, and begin again in the right one. The README shows how to look first |
| **If you skipped Lab 6** | Do its Part C now. It takes ten minutes |

**1. Make the folder a repository**, and give it a front page and a list of what to ignore:

```
cd ~/naija-markets
git init
cp ~/the-data-engineering-path-labs/labs/ch07/project-start/.gitignore .
cp ~/the-data-engineering-path-labs/labs/ch07/project-start/README.md .
```

The dot at the end of the last two lines means "to the folder I am standing in".

**2. Retire the fingerprints.** Git does their work now, and does it better:

```
rm docs/fingerprints.txt
```

**3. Look before you commit.** Do this every time.

```
git status --short
git add .
git status --short
```

`git add .` adds everything in this folder that is not ignored. Read the list. You should see your three pages, `README.md` and `.gitignore`, and nothing else.

**4. Make the first commit.**

```
git commit -m "Start the project with three pages"
```

**5. Make a change, look at it, and commit it.** Open the inventory with `nano docs/source-inventory.md`, and put your name after `Owner:`. If you left gaps in it, fill in one sheet now. Then:

```
git diff
git add docs/source-inventory.md
git commit -m "Say who keeps the inventory"
git log --oneline
```

**6. Check the whole folder.**

```
bash ~/the-data-engineering-path-labs/labs/ch07/check_project.sh
```

It should end with `Your project is in order.`

## Part C — Optional: keep a copy on GitHub

A copy on another computer is what saves you when a laptop is stolen or a disk fails. You need an account with GitHub or a similar service, which is free, and you make it yourself.

1. Sign in, and make a new repository called `naija-markets`. Choose **Private**. Do not let it add a README, because you have one.
2. Your e-mail address is recorded in every commit. If you would rather not show it, GitHub gives you a private address to use instead. Look for "Email" in your account's settings, and put that address in `git config --global user.email` before you commit any more.
3. GitHub shows you the two or three lines to type, with your own address in them. They begin with `git remote add origin`, and end with `git push -u origin main`.
4. Git asks you to sign in. GitHub does not accept your account's password here. Its help page explains what to use instead: <https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git>.

What each screen shows is not printed here, because the website changes. If this part gives you trouble, leave it. The next chapters do not need it.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `fatal: not a git repository` | You are in another folder. Type `pwd`. Your practice is in `~/practice/rate-page`, and your project in `~/naija-markets` |
| `Author identity unknown` | Do section 7.3 first: `git config --global user.name`, and then `user.email` |
| A screen full of text that will not go away | Git is showing it page by page. Press `q` |
| An editor has opened that you do not know | Git wants a message. If it is `vim`, type `:q!` and Enter. Then commit again, with `-m "Your message"` |
| `nothing to commit` | You have not saved the file in nano, or not typed `git add` |
| `CONFLICT` | Section 7.9. `git merge --abort` takes you back to where you were before the merge |
| `git status` lists more files than you expect | You are in the wrong folder, or a folder above yours is a repository. Look before you touch anything: `git rev-parse --show-toplevel` prints the folder that the repository begins in, and `git log --oneline -3` shows whether it has a history. Then go to the right folder with `cd`, and begin there. A `.git` that you did not expect may hold somebody's work, so do not delete it |
| The practice has got into a muddle | Delete `~/practice/rate-page`, and begin section 7.4 again. Nothing else depends on it |

## If you skipped something

- **Lab 6, Part C.** Do it now, before Part B. It takes ten minutes.
- **Part B of this lab.** From here on, `labs/project/README.md` gives you the project as it stood at the end of any lab, and you go on from there.
- **Part C of this lab, and the second reading.** Nothing in a first reading needs them.

## Part D — Questions for your notebook

1. `password.txt` was deleted one minute after it was committed. Why could `git show` still print it? What would you do first if it had been a real password?
2. When would you use `git restore`, and when `git revert`?
3. Why are your commit codes different from the book's in Part A, step 1, and the same in step 2?
4. Chapter 6 kept a file of fingerprints. Name two things Git tells you that the file could not.
5. You have changed three files. Two belong to one idea, and one to another. What do you type?

Compare your answers with section 7.8 (question 1), section 7.6 (question 2), section 7.10 (question 3), sections 7.1 and 7.5 (question 4) and section 7.4 (question 5).

## Done when

- [ ] `diff` prints nothing, or only a difference in Git's wording
- [ ] `check_project.sh` ends with `Your project is in order.`
- [ ] You have answered the five questions
