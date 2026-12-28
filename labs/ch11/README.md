# Lab 11 — A box for your program, and a database

You will run programs in containers, pack one of your own, and start a database with one command. At the end, your project keeps real exchange rates in a table that you can question.

Time: about 2 hours, and the time it takes to download about 400 MB: 130 MB for Docker, and 270 MB for the images. You need about 3 GB of free disk.

> **Synthetic data.** The rates in `publisher/source/` and the people are invented for teaching. The rates you fetch in Part C are real.

## What is here

| File | What it holds |
| --- | --- |
| `Dockerfile`, `.dockerignore` | The packing list for the fetcher, and what must stay out |
| `compose.yaml` | Three services: the publisher, the fetcher and the database |
| `src/` | `fetcher/` and `cbn_day.py` from Lab 10, and `ratesparser/` from Lab 9 |
| `publisher/` | The publisher from Lab 10, with its three days of rates |
| `requirements.txt` | The libraries that go into the box |
| `sql/rates.sql`, `sql.sh` | A table for the rates, and a short way to ask the database something |
| `steps.py` | Reads Docker's report of a build, and says which steps were kept |
| `leaky/`, `look_inside.py` | The box with a deleted secret, and the program that finds it. Second reading A |
| `answers/` | One way to do Part B |
| `project/` | What Part C adds to your project. Two of its names begin with a dot, so use `ls -A` |
| `break_it.py` | Makes the four mistakes for `commands.sh` |
| `commands.sh`, `expected_output.txt` | Everything the chapter types, and what it prints |
| `tour_output.txt` | What Tunde saw, what three tags meant, and Ada's Part C, all on 24 December 2026 |

## Install Docker

**On Windows, use Ubuntu in WSL for this lab, and not Git Bash.** Lab 6 shows how to install it. Docker needs WSL version 2. In PowerShell, `wsl -l -v` shows a 2 under VERSION.

**In Ubuntu**, with or without Windows around it:

```
sudo apt update
sudo apt install -y docker.io docker-compose-v2 docker-buildx
sudo usermod -aG docker "$USER"
```

The last line lets you use Docker without `sudo`. It takes effect when you log in again, so close every Ubuntu window and open a new one. If `docker` still complains about permission, restart the computer. (Whoever may use Docker can do anything on that computer. On your own laptop that is you already. On a shared server, ask first.)

**On a Mac**, or if you prefer a program with windows, install Docker Desktop from <https://docs.docker.com/get-started/get-docker/>. Read its licence if you work for a large company, because it is not free for everybody. On Windows, open its settings and switch on the integration with your Ubuntu.

Then try it:

```
docker run --rm hello-world
docker compose version
```

**If you see `Cannot connect to the Docker daemon`**, the engine is not running. In Ubuntu, type `sudo service docker start`. With Docker Desktop, open the program.

**If your computer cannot run Docker** because it is too small, too old, or not yours, read the chapter without the lab. Part 3 runs on DuckDB, which you have. You will miss only the notes about PostgreSQL.

## Before you start

| To begin the lab | |
| --- | --- |
| **You need** | Docker, about 3 GB of free disk, and 270 MB of downloads. On Windows, a terminal in WSL |
| **Folder** | `cd ~/the-data-engineering-path-labs/labs/ch11` |
| **Environment** | None. Your computer's own Python 3 is enough, because everything else is in a box |
| **Must match the book** | Everything in `expected_output.txt` |
| **May differ** | What Docker prints while it builds, sizes, and the codes of images and containers |

**You can leave this lab out.** If Docker does not run on your computer, read the chapter and go on. Lab 12 has the one file and the two days that you would be missing.
If `labs/ch11` is not in your copy of the lab files, bring the copy up to date with `git pull`. This lab needs no Python environment. Your computer's own Python 3 is enough, because everything else is in a box.

Download the images while you have a good connection:

```
docker pull python:3.13.18-slim
docker pull python:3.9.25-slim
docker pull postgres:16.16
```

They are about 45 MB, 47 MB and 172 MB.

## Part A — Type the chapter

Read sections 11.3 to 11.9 in this folder, and type as you go. These help:

- In section 11.3, type `RATES=publisher/source/2025-01-13.csv` first.
- `docker ps -a` prints wide lines. The chapter chooses the columns with `--format 'table {{.Names}}\t{{.Image}}\t{{.State}}'`.
- In section 11.6 you need a second window for the publisher.
- The password that you make in section 11.6 lives only in that window. **If you open a new window, the database still has the old one.** Nothing in this lab asks you for it, because `psql` runs inside the container. If a program from outside is refused, start again with `docker compose down --volumes`, a new password, and `docker compose up -d --wait db`.

Do the four mistakes of "Break it on purpose" by hand, in nano. After each one, put the files back:

```
git restore Dockerfile .dockerignore compose.yaml
```

After the first one, delete the `.env` that you made, with `rm .env`. After the third and the fourth, type `docker compose down --volumes`.

## Part B — A box for the gate

Any colleague should be able to check a file of rates, with or without Python. Write `Dockerfile.gate`:

1. Begin with the same Python as the other one.
2. Copy only `src/ratesparser/`. The gate needs no libraries.
3. Make an ordinary user, and become that user.
4. When the box starts, it runs `python -m ratesparser`.

Pack it, and test it on a file that you fetched in Part A:

```
docker build -t gate:1 -f Dockerfile.gate .
docker run --rm -v ./work:/work:ro gate:1 /work/cbn_2025-01-15.csv; echo $?
docker run --rm --entrypoint id gate:1 -un
```

You should see four averages and a 0, and then the name of your ordinary user, and not `root`. One answer is in `answers/`.

## Part C — Your project gets a box and a database

| Before you type | |
| --- | --- |
| **You need** | Docker, running. `~/naija-markets` from Lab 10, with its `.env`. The two days that you chose in Chapter 10 |
| **Folder** | `~/naija-markets`. Take the lab's containers down first, with `docker compose down` in the lab's folder |
| **Environment** | None. If your prompt begins with `(.venv)`, that does no harm |
| **Should match the book** | `CREATE TABLE`, one `COPY` for each day, and two rows of 13 in the first answer |
| **May differ** | The dates and the rates, because your days are not Ada's |
| **If it goes wrong** | `docker compose down --volumes`, typed in your project, empties the project's database, and nothing else is lost: the files in `work` are still there to load again. The README has a table of messages |
| **If you skipped the lab** | Go on to the checkpoint, and then to Chapter 12 |

The session is in `tour_output.txt`. Do it on a branch.

```
LAB=~/the-data-engineering-path-labs/labs/ch11
cd ~/naija-markets
git switch -c boxes
cp $LAB/Dockerfile $LAB/.dockerignore $LAB/requirements.txt $LAB/sql.sh .
cp $LAB/project/compose.yaml $LAB/project/.env.example $LAB/project/requirements-dev.txt .
cp -r $LAB/sql .
```

`requirements.txt` now has only what the program needs, because it goes into the box. `requirements-dev.txt` adds pytest, for you. From now on, install that one in your environment.

Your `.env` from Lab 10 has the address in it already. Add a password, without seeing it:

```
python3 -c "import secrets; print('POSTGRES_PASSWORD=' + secrets.token_hex(16))" >> .env
git check-ignore .env
grep -c POSTGRES_PASSWORD .env
```

You should see `.env`, and then `1`. Type the first line once only.

Pack the box, look inside it, and fetch two recent working days. Use the two days that you chose in Chapter 10, here and in all the commands below:

```
docker build -t naija-fetch:1 .
docker run --rm --entrypoint ls naija-fetch:1 -A
mkdir -p raw work
docker compose run --rm fetch 2026-12-22
docker compose run --rm fetch 2026-12-23
```

Start the database, make the table, and load both days:

```
docker compose up -d --wait db
bash sql.sh < sql/rates.sql
bash sql.sh -c "\copy fx_rate FROM STDIN CSV HEADER" < work/cbn_2026-12-22.csv
bash sql.sh -c "\copy fx_rate FROM STDIN CSV HEADER" < work/cbn_2026-12-23.csv
```

Now ask it three questions of your own. Say what you expect before you press Enter, as you did in Lab 5.

When you finish, `docker compose down` stops the database and keeps your rates. Then commit, and merge:

```
docker compose down
git status --short
git add .dockerignore .env.example Dockerfile compose.yaml requirements.txt requirements-dev.txt sql sql.sh
git commit -m "Give the fetcher a box, and the rates a database"
git switch main
git merge boxes
git branch -d boxes
```

## Check the whole lab

Take your own containers down first, because the script needs the same ports. Then, in this folder:

```
docker compose down
bash commands.sh > my_output.txt 2>&1
diff my_output.txt expected_output.txt
```

It takes several minutes, and on a slow computer a quarter of an hour. It works on a copy, and its containers and its volume have names of their own, so it does not touch yours. It does pack `fetch:1` and `gate:1` again under the same names. It also needs a few names that the chapter prints, such as `box-one`. If you have one of those left from typing, the script says so, does nothing, and shows you the line that removes it. If `diff` prints nothing, your computer agrees with the book.

If you have changed a file in this folder, whatever you changed may show. That is harmless.

In Git Bash with Docker Desktop, two lines more are different, and both are harmless. `sha256sum` puts a `*` before the name of the file. At the end, `rm` may say that it cannot remove a folder called `lab11.` and some letters. It is an empty copy in your temporary files, and you can delete it later.

The book's output came from Docker 29.1.3 on Ubuntu 24.04.

## Tidy up

```
docker compose down --volumes
docker image rm fetch:1 gate:1 hello-world python:3.9.25-slim
```

The first line throws away the *lab's* database, and not your project's. The third mistake also leaves a store without a name behind, of about 40 MB. `docker volume ls` shows it as a long row of letters and figures, and `docker volume rm` with that name removes it. Keep the other two images, because your project uses them.

## Done when

- [ ] `diff` shows nothing
- [ ] You have seen the rows come back after `docker compose down`, and seen them gone after `--volumes`
- [ ] You have seen each of the four mistakes, and can say when each would have been noticed
- [ ] Your own box checks a file, and does not run as root
- [ ] Your project's database has two real days in it, and `git status` does not mention `.env`

## When something goes wrong

| What you see | What to do |
| --- | --- |
| `permission denied while trying to connect to the Docker daemon` | You are not in the `docker` group yet. Close every window and open a new one |
| `port is already allocated`, `address already in use`, or `ports are not available` | Something else is using 8765 or 5432. Close Lab 10's publisher. If you have PostgreSQL on this computer already, leave it alone, and give the lab another hatch: change `127.0.0.1:5432` to `127.0.0.1:5433` in `compose.yaml`, here and in your project. Then `diff` shows the new number in two places, and nothing else |
| `required variable POSTGRES_PASSWORD is missing a value` | Make one up, as section 11.6 does. In the project, look at `.env` |
| `PermissionError` when the box writes to `work` or `raw` | On Linux, the folder must belong to user number 1000. Type `id -u`. If you see another number, put it in the Dockerfile in place of 1000, and pack again |
| `toomanyrequests` | Docker Hub limits how much you may download without an account. Wait an hour |
| `No space left on device` | `docker system df` shows what Docker keeps. Remove images that you do not need, by name |
