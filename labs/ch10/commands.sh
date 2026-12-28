#!/usr/bin/env bash
# Chapter 10 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch10 folder, with this lab's environment switched on, and with no
# publisher open in another window:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# It opens a publisher of its own, works on a copy of this folder, and closes the
# publisher at the end. It takes about half a minute, because the waits are real.

set -u
cd "$(dirname "$0")" || exit 1
COPY="$(mktemp -d)"
PUBLISHER=""
trap 'if [ -n "$PUBLISHER" ]; then kill "$PUBLISHER"; wait "$PUBLISHER"; fi 2>/dev/null; cd /; rm -rf "$COPY"' EXIT
mkdir "$COPY/ch09" "$COPY/ch10"
cp -r ../ch09/ratesparser "$COPY/ch09"
cp -r fetcher tests answers prompts source ./*.py ./*.ini ./*.sh "$COPY/ch10"
cp -r fetcher "$COPY/fetcher.original"
cd "$COPY/ch10" || exit 1

unset RATES_URL RATES_KEY RATES_TIMEOUT RATES_TRIES
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 NO_COLOR=1 COLUMNS=80
export PYTEST_ADDOPTS="-p no:cacheprovider"

NARROW=''
# In Git Bash on Windows, the environment's Python is called python, not python3.
if [ -x "${VIRTUAL_ENV:-}/Scripts/python.exe" ]; then
    python3() { python "$@"; }
    # There, pytest leaves the last column of the window empty.
    export COLUMNS=81
    NARROW='s/ \[100%\]$/[100%]/'
fi

LOG="$COPY/window.txt"
python publisher.py > "$LOG" 2>&1 &
PUBLISHER=$!
for _ in $(seq 1 100); do
    [ -s "$LOG" ] && break
    sleep 0.1
done
SEEN=0

run() {
    # Print the command as you would type it, then run it. The time that pytest took,
    # and the reason it prints after a failed test's name, are left out: they are not
    # the same on every computer.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | sed -E -e 's/(passed|failed) in [0-9.]+s( \([0-9:]+\))?$/\1/' \
        -e 's/^(FAILED [^ ]+) - .*/\1/' -e '/^(FAILED|tests)/s#\\#/#g' -e "$NARROW"
    printf '\n'
}

here() {
    # The same, for a command that changes this shell: export, and source.
    printf '$ %s\n\n' "$1"
    eval "$1"
}

window() {
    # What has appeared in the publisher's window since the last time we looked.
    printf '(In the publisher'"'"'s window)\n'
    tail -n "+$((SEEN + 1))" "$LOG" | tr -d '\r'
    SEEN=$(wc -l < "$LOG")
    printf '\n'
}

skip() { SEEN=$(wc -l < "$LOG"); }

prompt() {
    # Play one session at the Python prompt.
    python3 play.py "prompts/$1.txt"
    printf '\n'
}

note() { printf '(%s)\n\n' "$1"; }
section() { printf '==== %s ====\n\n' "$1"; }
mend() { rm -r fetcher; cp -r "$COPY/fetcher.original" fetcher; }

section "10.1 Three mornings, three files"
window
here 'export SITE=http://127.0.0.1:8765'
run 'cat night.sh'
run 'RATES_URL=$SITE/cut bash night.sh 2025-01-14'
run 'RATES_URL=$SITE/busy bash night.sh 2025-01-15'
run 'RATES_URL=$SITE/rates bash night.sh 2025-01-18'
run 'ls inbox'
run 'cat inbox/2025-01-14.csv'
run 'cat inbox/2025-01-15.csv'
run 'cat inbox/2025-01-18.csv'
run 'PYTHONPATH=../ch09 python3 -m ratesparser inbox/2025-01-14.csv; echo $?'
run 'rm -r inbox'
skip

section "10.3 Names, addresses and ports"
run "python3 -c \"import socket; print(socket.gethostbyname('localhost'))\""
prompt environ

section "10.4 One request, one answer"
run 'curl -s -i "$SITE/rates/2025-01-13.csv"'
window
run 'curl -s "$SITE/rates/2025-01-13.csv" | wc -c'
run 'curl -s -o half.csv "$SITE/cut/2025-01-14.csv"; echo $?'
run 'wc -c < half.csv'
rm half.csv

section "10.5 What the number means"
skip
run 'curl -s -I "$SITE/rates/2025-01-13.csv" | head -n 1'
run 'curl -s -I "$SITE/rates/2025-01-18.csv" | head -n 1'
run 'curl -s -I "$SITE/private/2025-01-13.csv" | head -n 1'
run 'curl -s -I "$SITE/closed/2025-01-13.csv" | head -n 1'
run 'curl -s -I "$SITE/busy/2025-01-13.csv" | head -n 1'

section "10.6 Ask from Python"
prompt ask
prompt wait
sleep 3  # the slow answer is still on its way, and would land in the next window

section "10.7 Wait, and try again"
skip
run 'RATES_URL=$SITE/busy python3 -m fetcher 2025-01-14; echo $?'
window
run 'RATES_URL=$SITE/busy RATES_TRIES=2 python3 -m fetcher 2025-01-13; echo $?'
run 'RATES_URL=$SITE/closed python3 -m fetcher 2025-01-13; echo $?'
run 'RATES_URL=$SITE/rates python3 -m fetcher 2025-01-18; echo $?'
run 'RATES_URL=$SITE/slow RATES_TIMEOUT=1 RATES_TRIES=2 python3 -m fetcher 2025-01-13; echo $?'

section "10.8 All of it, or nothing"
run 'RATES_URL=$SITE/cut RATES_TRIES=2 python3 -m fetcher 2025-01-15; echo $?'
run 'ls inbox'
run 'RATES_URL=$SITE/rates python3 -m fetcher 2025-01-14; echo $?'
run 'rm -r inbox'
run 'python3 stop_halfway.py plain'
run 'ls inbox; wc -c < inbox/2025-01-15.csv'
run 'rm -r inbox'
run 'python3 stop_halfway.py careful'
run 'ls inbox'
run 'RATES_URL=$SITE/rates python3 -m fetcher 2025-01-15'
run 'ls inbox'

section "10.10 Where to keep a secret"
run 'RATES_URL=$SITE/private python3 -m fetcher 2025-01-13; echo $?'
note 'In nano: write the file .env, as the chapter shows it'
printf 'RATES_URL=%s/private\nRATES_KEY=lab-key-0000\n' "$SITE" > .env
run 'chmod 600 .env'
run 'ls -l .env | cut -c 1-10'
here 'set -a; source .env; set +a'
run 'python3 -m fetcher 2025-01-13; echo $?'
run 'python3 -c "import fetcher; print(fetcher.read_settings())"'
skip
run 'curl -s -o answer.txt "$SITE/private/2025-01-13.csv?key=$RATES_KEY"'
run 'curl -s -o answer.txt -H "Authorization: Bearer $RATES_KEY" "$SITE/private/2025-01-13.csv"'
window
here 'unset RATES_URL RATES_KEY'
rm answer.txt

section "10.11 A list for programs"
prompt json
run 'RATES_URL=$SITE/list python3 cbn_day.py 2025-01-15'
run 'cat work/cbn_2025-01-15.csv'
run 'RATES_URL=$SITE/list python3 cbn_day.py 2025-01-18; echo $?'

section "Lab 10, Part A. The tests"
run 'python3 -m pytest -q'

section "Lab 10, Part B. A page that is not a file"
rm -rf inbox
run 'RATES_URL=$SITE/welcome python3 -m fetcher 2025-01-13; echo $?'
run 'cat inbox/2025-01-13.csv'
rm -r inbox
note 'Write the test, in tests/test_sign_in.py'
cp answers/test_sign_in.py tests/
run 'python3 -m pytest -q --tb=no'
note 'Write the rule, in fetcher/download.py'
cp answers/download.py fetcher/
run 'python3 -m pytest -q'
run 'RATES_URL=$SITE/welcome python3 -m fetcher 2025-01-13; echo $?'
rm tests/test_sign_in.py
mend

section "Break it on purpose"
note 'Mistake 1. Try everything again'
python3 break_it.py everything
skip
run 'RATES_URL=$SITE/rates RATES_TRIES=3 python3 -m fetcher 2025-01-18; echo $?'
window
run 'python3 -m pytest -q --tb=no'
mend
note 'Mistake 2. Wait for ever'
python3 break_it.py forever
run 'python3 -m pytest -q --tb=no'
mend
note 'Mistake 3. Write straight to the file'
python3 break_it.py plain
run 'python3 -m pytest -q --tb=no'
mend
note 'Mistake 4. Let the key be printed'
python3 break_it.py showkey
here 'set -a; source .env; set +a'
run 'python3 -c "import fetcher; print(fetcher.read_settings())"'
unset RATES_URL RATES_KEY
run 'python3 -m pytest -q --tb=no'
mend

section "Second reading A. Everybody at once"
run 'python3 crowd.py'

section "Second reading B. Did it work?"
run 'curl -s -X POST "$SITE/orders"; echo $?'
run 'curl -s -X POST "$SITE/orders"; echo $?'
run 'curl -s "$SITE/orders"'
