# Lab 6 — Files, bytes and the shell

You will set up a place to type commands, see what is really inside a file, and give your project its first home on a computer.

Time: about 2 hours and 30 minutes. Part A takes up to an hour of that, and most of it is waiting.

> **Synthetic data.** Every file in `data/` is invented for teaching. The exchange rates are not real CBN rates, and the four companies are fictional. See `data/README.txt`.

## What is here

| File | What it holds |
| --- | --- |
| `check_workstation.sh` | Checks that your computer is ready |
| `data/` | The practice files |
| `commands.sh` | The chapter's commands, in order |
| `expected_output.txt` | What those commands should print |
| `tour_output.txt` | What Ada saw when she typed the commands that depend on who and where you are |
| `project-start/` | Three pages to start your project with |
| `check_project.sh` | Checks your project folder |

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | A computer on which you may install programs, and the internet. Nothing from an earlier lab |
| **Folder** | None until Part B. From then on, `~/the-data-engineering-path-labs/labs/ch06` |
| **Environment** | None. Chapter 8 is the first that needs one |
| **Must match the book** | Everything in `expected_output.txt`. Step 4 of Part B shows how to compare |
| **May differ** | The wording of `file`, the letters at the front of `ls -l`, and everything on a Mac. Part B has the list |

## Part A — Set up a terminal

Choose your system. You do this once.

### Windows 10 or 11

You will install **WSL**, the Windows Subsystem for Linux. It puts a real Linux, called Ubuntu, inside Windows, and leaves the rest of Windows as it was. You need a Windows account that is allowed to install programs. If the computer belongs to your school or employer, ask first.

1. Click the Start button and type `PowerShell`. Right-click **Windows PowerShell** and choose **Run as administrator**.
2. Type this line and press Enter:

   ```
   wsl --install -d Ubuntu-24.04
   ```

   The end of the line asks for the version of Ubuntu this book was tested on. It downloads about half a gigabyte.
3. Restart the computer if you are told to.
4. Open **Ubuntu 24.04** from the Start menu. The first time, it asks you to choose a user name and a password. Use a short name in small letters. Nothing appears on the screen while you type the password. That is normal.
5. In the Ubuntu window, type these two lines, one at a time. The first asks for the password you chose.

   ```
   sudo apt update
   sudo apt install -y file nano git python3 python3-venv python3-pip
   ```

`sudo` means "do this as the administrator", and `apt` is the program that installs other programs on Ubuntu.

**If you see a message about virtualization.** Your computer has a feature that lets one system run inside another, and it may be switched off. To check, press Ctrl+Shift+Esc to open Task Manager, choose **Performance** and then **CPU**, and look for **Virtualization**. If it says Disabled, it is turned on in the settings that appear before Windows starts, called the BIOS or UEFI. The way in differs from one make to another. Search for the name of your computer with the words "enable virtualization".

**If WSL will not install at all.** You can still do this chapter. Install Git for Windows from <https://git-scm.com/download/win>, and open **Git Bash** from the Start menu. The commands in this lab printed the same answers there. You will need WSL, or another way to run Linux, from Chapter 11.

### Mac

Open **Terminal**. It is in Applications, inside Utilities. Type `bash` and press Enter, so that you are using the same shell as the book. Then type:

```
xcode-select --install
```

A window opens and offers to install Apple's command-line tools, which include Git and Python 3. If that Python is older than 3.11, get a newer one from <https://www.python.org/downloads/> before Chapter 8.

### Linux

Open the program called **Terminal**. On Ubuntu or Debian, type:

```
sudo apt update
sudo apt install -y file nano git python3 python3-venv python3-pip
```

## Part B — Get the files, and run the commands

**1. Fetch the lab files.** In your terminal, type these lines one at a time:

```
cd ~
git clone https://github.com/Ezechis/the-data-engineering-path-labs
cd the-data-engineering-path-labs/labs/ch06
```

The second line copies all the book's lab files to your computer. Chapter 7 explains Git. For now, treat it as a way of downloading a folder.

**2. Check the computer.**

```
bash check_workstation.sh
```

You should see a `PASS` line for each check, and `Ready: no failures.` at the end. A `WARN` line is advice about a later chapter. Fix each `FAIL` line and run it again.

**3. Type the chapter's commands.** Read sections 6.3 to 6.10 with the terminal open, and type as you go. Before each command, say what you expect. Section 6.3 and section 6.4 can be typed anywhere. From section 6.5 on, stay in this folder.

**4. Prove that yours match the book's.**

```
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

If `diff` prints nothing, every line is the same.

The expected output was captured on Ubuntu 24.04. These differences are harmless:

- `file` describes files in its own words, and the words change with its version. Debian 12 says `CSV text` for both rate files.
- On a **Mac**, expect more differences. `wc` puts spaces before its numbers, and `file` uses other words. The Mac's `od` does not know the `z` in `-tx1z`. Use `hexdump -C` instead, which shows the same bytes. A Mac usually ignores capital letters in file names, so `cat Rate.txt` and `whoamI` may work where the book shows an error. The book was not tested on a Mac, so tell us what you see.
- On Ubuntu installed as a computer's own system, `ls -l` may show `-rw-rw-r--` where the book has `-rw-r--r--`. Your group may change the file as well as read it.

If a command does not give you the prompt back, hold down Ctrl and press C, and type it again.

Work out the reason for any other difference. Find the command in `commands.sh` and run it by itself.

## Part C — Give your project a home

| Before you type | |
| --- | --- |
| **You need** | The lab files, fetched in section 6.5. Your sheets from Part 1, or none: the starting pages have gaps you can fill later |
| **You start in** | `~/the-data-engineering-path-labs/labs/ch06`, and you end in `~/naija-markets` |
| **Should match the book** | The names of the three pages, `OK` and `FAILED`, and the last line of the checker |
| **May differ** | The number of lines still marked `...`, and your name in the path |
| **If it goes wrong** | Nothing here can harm the lab files. Copy the three pages again, and start from there |

**1. Make the folder and copy in the three starting pages.** From this folder:

```
mkdir -p ~/naija-markets/docs
cp project-start/*.md ~/naija-markets/docs/
cd ~/naija-markets
ls docs
```

The `-p` tells `mkdir` to make `naija-markets` as well as the `docs` inside it. In `project-start/*.md`, the star stands for "any name", so the line copies all three pages.

**2. Type in your own work.** Open the inventory in **nano**, a small text editor that runs in the terminal:

```
nano docs/source-inventory.md
```

Move with the arrow keys. Replace each `...` with what you wrote on your sheets in Chapter 3. To save, press Ctrl+O and then Enter. To leave, press Ctrl+X. Do sheet A today. Come back to the other three when you can.

Then open `docs/table-design.md` and `docs/first-questions.md` in the same way. Change what your own sketch did differently, and copy in your five SQL questions.

Did you put these pages off in Part 1? Leave the gaps marked `...` for now. The checker counts them for you.

**3. Take the fingerprints.**

```
sha256sum docs/*.md > docs/fingerprints.txt
sha256sum -c docs/fingerprints.txt
```

On a Mac, type `shasum -a 256` wherever you see `sha256sum`.

**4. Change one page, and see it caught.**

```
echo "Checked again on Monday." >> docs/table-design.md
sha256sum -c docs/fingerprints.txt
```

One line now says `FAILED`. You made that change on purpose, so take the fingerprints again with the first command in step 3.

**5. Check the whole folder.**

```
bash ~/the-data-engineering-path-labs/labs/ch06/check_project.sh
```

It should end with `Your project is in order.`

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `No such file or directory` | You are in another folder, or a letter is different. Type `pwd`, and then `ls` |
| `command not found` | A typing mistake, or the program is not there. `bash check_workstation.sh` tells you which one is missing |
| `Permission denied` | You left out `bash` at the front of the line: `bash commands.sh` |
| The prompt shows `>` and waits | A quotation mark is open. Press Ctrl+C, and type the line again |
| The prompt does not come back | Press Ctrl+C. In `less`, press `q`. In nano, press Ctrl+X |
| A practice file is not as it was | `git restore .` in this folder brings the book's files back. In Lab 7 you learn why |
| `fatal: destination path … already exists` | You have fetched the files before. `cd ~/the-data-engineering-path-labs`, and `git pull` |
| `check_project.sh` ends with a problem | It names the file. Copy that page again from `project-start/`, or fill in what is missing |

## If you skipped something

- **Your sheets from Part 1.** You do not need them. The pages in `project-start/` have gaps, and you can fill them later.
- **Part C of this lab.** Lab 7 needs the three pages. Do Part C then. It takes ten minutes.
- **The second reading.** Nothing in a first reading needs it.

## Part D — Questions for your notebook

1. `naira.txt` holds 10 characters. Why is it 12 bytes?
2. The spreadsheet's file is 16 bytes longer than the original. Account for all 16.
3. `wc -l` printed 13 and there are 12 rates. Which command would you give a colleague who wants the 12?
4. A command prints nothing. Name two things that could mean.
5. You run a line ending in `>> dollars.csv` every morning for a week. What is in the file on Friday?
6. Somebody sends you a file and says "I haven't touched it." How would you check?

Compare your answers with section 6.6 (question 1), section 6.7 (question 2), section 6.5 (question 3), sections 6.3 and 6.9 (question 4), section 6.8 (question 5) and section 6.10 (question 6).

## Done when

- [ ] `check_workstation.sh` ends with `Ready: no failures.`
- [ ] `diff` prints nothing, or only the harmless differences above
- [ ] `check_project.sh` ends with `Your project is in order.`
- [ ] You have answered the six questions
