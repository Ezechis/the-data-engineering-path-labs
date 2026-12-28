#!/usr/bin/env bash
# Chapter 11 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch11 folder. Close Lab 10's publisher first, and take down this
# lab's own containers with "docker compose down":
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# It works on a copy of this folder, and its containers and its volume have names of
# their own, so your database is safe. The first run downloads about 270 MB. After
# that it takes several minutes, because it sets up a new database five times.

set -u
cd "$(dirname "$0")" || exit 1

# The chapter prints these names, so this script needs them too, and deletes them at the end.
# If one is taken, it may be something of yours. Then nothing is touched.
taken=""
for name in box-one box-two sleeper; do
    if docker container inspect "$name" > /dev/null 2>&1; then taken="$taken    docker rm -f $name"$'\n'; fi
done
for name in lab11-leak lab11-order lab11-leaky; do
    if docker image inspect "$name" > /dev/null 2>&1; then taken="$taken    docker image rm $name"$'\n'; fi
done
if [ -n "$taken" ]; then
    printf 'Nothing was done. These names are taken, perhaps because you have typed the chapter.\n'
    printf 'If you do not need them any more, type these lines, and start again:\n%s' "$taken"
    exit 1
fi

PLACE="${TMPDIR:-/tmp}"
case "$(uname -s)" in
MINGW* | MSYS*)
    # Git Bash on Windows changes paths before Docker sees them. This stops it.
    export MSYS_NO_PATHCONV=1
    PLACE="$(cygpath -u "$LOCALAPPDATA")/Temp"
    python3() { python "$@"; }
    ;;
esac
COPY="$(mktemp -d "$PLACE/lab11.XXXXXX")"
PUBLISHER=""
export COMPOSE_PROJECT_NAME=lab11check COMPOSE_PROGRESS=quiet
export PYTHONUTF8=1

clean_up() {
    if [ -n "$PUBLISHER" ]; then kill "$PUBLISHER"; wait "$PUBLISHER"; fi 2> /dev/null
    export POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-none}"
    docker compose --profile job down --volumes > /dev/null 2>&1
    docker rm -f box-one box-two sleeper > /dev/null 2>&1
    docker image rm -f lab11-leak lab11-order lab11-leaky > /dev/null 2>&1
    cd / && rm -rf "$COPY"
}
trap clean_up EXIT

cp -r src publisher sql answers leaky ./*.py ./*.sh requirements.txt Dockerfile compose.yaml .dockerignore "$COPY"
cd "$COPY" || exit 1
mkdir original && cp Dockerfile compose.yaml .dockerignore original
unset RATES_URL RATES_KEY RATES_TIMEOUT RATES_TRIES POSTGRES_PASSWORD

run() {
    # Print the command as you would type it, then run it.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | sed -E -e 's/lab11check/lab11/g' -e 's/^time=.*level=.*$//' | tr -d '\r'
    printf '\n'
}

here() {
    # The same, for a command that changes this shell.
    printf '$ %s\n\n' "$1"
    eval "$1"
}

silent() {
    # The same, for a command that prints other names and times on every computer.
    printf '$ %s\n(Its report is left out. The names and times in it are never the same twice.)\n\n' "$1"
    eval "$1" > report.txt 2>&1 || { printf 'IT FAILED\n'; tail -n 20 report.txt; }
}

note() { printf '(%s)\n\n' "$1"; }
section() { printf '==== %s ====\n\n' "$1"; }
mend() { cp original/* original/.dockerignore .; }

for image in hello-world python:3.13.18-slim python:3.9.25-slim postgres:16.16; do
    docker pull -q "$image" > /dev/null || exit 1
done

section "11.3 Run somebody else's box"
run 'docker run --rm hello-world | head -n 3'
run 'docker run --rm python:3.13.18-slim python --version'
run 'docker run --rm python:3.9.25-slim python --version'
run 'docker run --name box-one python:3.13.18-slim python -c "print(1 + 1)"'
run 'docker run --name box-two python:3.13.18-slim python -c "print(2 + 2)"'
sleep 2  # Docker needs a moment to write down that the second one has finished
run "docker ps -a --filter name=box- --format 'table {{.Names}}\t{{.Image}}\t{{.State}}'"
run 'docker rm box-one box-two'
run "docker ps -a --filter name=box- --format 'table {{.Names}}\t{{.Image}}\t{{.State}}'"

section "11.3 Tunde's computer, in one line"
RATES=publisher/source/2025-01-13.csv
here "RATES=$RATES"
run 'docker run --rm -v .:/lab:ro -w /lab/src python:3.9.25-slim python -m ratesparser ../$RATES 2>&1 | tail -n 1'
run 'docker run --rm -v .:/lab:ro -w /lab/src python:3.13.18-slim python -m ratesparser ../$RATES'

section "11.4 What a box can see, and what it forgets"
run 'docker run --rm python:3.13.18-slim head -n 1 /etc/os-release'
run 'docker run --rm python:3.13.18-slim ls /home'
run 'docker run --rm python:3.13.18-slim sh -c "echo hello > /note.txt; cat /note.txt"'
run 'docker run --rm python:3.13.18-slim cat /note.txt'
run 'mkdir -p work raw'
run 'docker run --rm -v ./work:/work python:3.13.18-slim sh -c "echo hello > /work/note.txt"'
run 'cat work/note.txt'
run 'rm -f work/note.txt'

section "11.5 The packing list"
silent 'docker build -t fetch:1 .'
run 'docker run --rm fetch:1 --help | head -n 1'
run 'docker run --rm fetch:1 2025-01-15; echo $?'
run 'docker build --progress=plain -t fetch:1 . 2>&1 | python3 steps.py'
note 'In nano: add a line with a comment to the end of src/cbn_day.py'
# A number that is new each time, or Docker would remember the layer from the last run.
echo "# Changed: $RANDOM$RANDOM" >> src/cbn_day.py
run 'docker build --progress=plain -t fetch:1 . 2>&1 | python3 steps.py'

section "11.6 Talking to a box"
python3 publisher/publisher.py > window.txt 2>&1 &
PUBLISHER=$!
for _ in $(seq 1 100); do
    [ -s window.txt ] && break
    sleep 0.1
done
note 'In another window: python3 publisher/publisher.py'
run 'curl -s -I http://127.0.0.1:8765/list | head -n 1'
run 'docker run --rm -e RATES_URL=http://127.0.0.1:8765/list -e RATES_TRIES=1 fetch:1 2025-01-15'
kill "$PUBLISHER"
wait "$PUBLISHER" 2> /dev/null
PUBLISHER=""
note 'Close the publisher with Ctrl+C'
run 'docker compose up -d --wait publisher; echo $?'
here "export POSTGRES_PASSWORD=\$(python3 -c 'import secrets; print(secrets.token_hex(16))')"
run 'docker compose up -d --wait publisher; echo $?'
run "docker compose ps --format 'table {{.Service}}\t{{.Image}}\t{{.State}}'"
run 'docker compose run --rm fetch 2025-01-15'
run 'cat work/cbn_2025-01-15.csv'
run 'docker compose logs --no-log-prefix publisher | tail -n 1'

section "11.7 A database in a box"
run 'docker compose up -d --wait db'
run "docker compose ps --format 'table {{.Service}}\t{{.Image}}\t{{.State}}'"
run 'docker compose port db 5432'
run 'cat sql.sh'
run 'bash sql.sh < sql/rates.sql'
run 'bash sql.sh -c "\copy fx_rate FROM STDIN CSV HEADER" < work/cbn_2025-01-15.csv'
run 'bash sql.sh -c "SELECT currency, central FROM fx_rate ORDER BY central DESC"'
run 'bash sql.sh -c "\copy fx_rate FROM STDIN CSV HEADER" < work/cbn_2025-01-15.csv'
run 'docker compose down'
run "docker compose ps -a --format 'table {{.Service}}\t{{.Image}}\t{{.State}}'"
run 'docker compose up -d --wait db'
run 'bash sql.sh -c "SELECT count(*) FROM fx_rate"'
run 'docker compose down --volumes'
run 'docker compose up -d --wait db'
run 'bash sql.sh -c "SELECT count(*) FROM fx_rate"'

section "11.9 Proving it"
run 'docker compose up -d --wait publisher'
run 'rm work/cbn_2025-01-15.csv'
run 'docker compose run --rm fetch 2025-01-15'
run 'sha256sum work/cbn_2025-01-15.csv'
docker compose down --volumes

section "Lab 11, Part B. A box for the gate"
note 'Write Dockerfile.gate'
cp answers/Dockerfile.gate .
silent 'docker build -t gate:1 -f Dockerfile.gate .'
run 'docker run --rm -v ./work:/work:ro gate:1 /work/cbn_2025-01-15.csv; echo $?'
run 'docker run --rm --entrypoint id gate:1 -un'

section "Break it on purpose"
note 'Mistake 1. Pack everything'
python3 break_it.py everything
echo 'RATES_KEY=lab-key-0000' > .env
silent 'docker build -t lab11-leak .'
run 'docker run --rm --entrypoint cat lab11-leak .env'
rm .env
mend
note 'Mistake 2. Pack in the wrong order'
python3 break_it.py order
silent 'docker build -t lab11-order .'
echo "# Changed: $RANDOM$RANDOM" >> src/cbn_day.py
run 'docker build --progress=plain -t lab11-order . 2>&1 | python3 steps.py'
mend
note 'Mistake 3. Give the database no volume'
python3 break_it.py novolume
run 'docker compose up -d --wait db'
run 'bash sql.sh < sql/rates.sql'
# Docker keeps the rows in a store without a name. Remember which, to remove it below.
NAMELESS="$(docker inspect --format '{{range .Mounts}}{{.Name}}{{end}}' "$(docker compose ps -aq db)")"
run 'docker compose down'
run 'docker compose up -d --wait db'
run 'bash sql.sh -c "SELECT count(*) FROM fx_rate"'
docker compose down --volumes
docker volume rm "$NAMELESS" > /dev/null
mend
note 'Mistake 4. Open the hatch to everybody'
python3 break_it.py open
run 'docker compose up -d db'
run 'docker compose port db 5432'
docker compose down --volumes
mend

section "Second reading A. What was taken out is still there"
run 'cat leaky/Dockerfile'
silent 'docker build -t lab11-leaky leaky'
run 'docker run --rm lab11-leaky cat /secret.txt'
run 'docker save lab11-leaky | python3 look_inside.py secret.txt'

section "Second reading B. A box is a program that is running"
run 'docker run -d --name sleeper python:3.13.18-slim sleep 600 > /dev/null'
run 'docker exec sleeper cat /proc/1/comm'
run 'docker rm -f sleeper'
run 'docker run --rm --memory 64m --memory-swap 64m python:3.13.18-slim python -c "x = bytearray(200_000_000)"; echo $?'
