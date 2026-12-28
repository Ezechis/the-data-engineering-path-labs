#!/usr/bin/env bash
# Chapter 29 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch29 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
rm -rf work
mkdir work
export DEPOT=http://127.0.0.1:8929

# In the book, the depot runs in a second terminal. Here it runs behind this one, and stops at the end.
python -c 'import socket; socket.create_server(("127.0.0.1", 8929)).close()' ||
    { echo "Something is running at port 8929 already. Is a depot still open in another terminal?"; exit 1; }
python depot.py work/depot > work/depot.log 2>&1 &
trap "kill $! 2> /dev/null; wait 2> /dev/null; cd / && rm -rf \"$COPY\"" EXIT
curl -s --retry 40 --retry-connrefused --retry-delay 1 "$DEPOT/naija" > work/ready.txt

section "29.1 January, twice"
run 'python make_trades.py'
run 'python january.py'
run 'python january.py --other'

section "29.3 Names, and no folders"
run 'head -c 58 work/trades.csv > work/note.txt'
run 'curl -s -T work/note.txt $DEPOT/naija/raw/trades/2026-03-31/note.txt'
run 'curl -s $DEPOT/naija/raw/trades/2026-03-31/note.txt'
printf '\n\n'
run 'curl -s -H "Range: bytes=0-7" $DEPOT/naija/raw/trades/2026-03-31/note.txt'
printf '\n\n'
run 'ls work/depot/things'
run 'curl -s $DEPOT/naija/raw/trades'
run 'curl -s -T work/note.txt -H "If-None-Match: *" $DEPOT/naija/raw/trades/2026-03-31/note.txt'
run 'cat work/depot/visitors.txt | tail -n 5'
run 'curl -s -I $DEPOT/naija/raw/trades/2026-03-31/note.txt | grep ETag'

section "29.4 Every visit counts"
run 'python thousand.py'
run 'python lake.py bring'
run 'python lake.py march'

section "29.5 A lake"
run 'curl -s "$DEPOT/naija?delimiter=/" | grep CommonPrefixes'
run 'curl -s "$DEPOT/naija?delimiter=/&prefix=large/" | grep CommonPrefixes'

section "29.6 The stock book"
run 'python books.py'
run 'curl -s $DEPOT/naija/trades/book/000002.json'
printf '\n\n'
run 'python books.py --then'

section "29.7 Two keepers"
run 'python two_keepers.py'
run 'python two_keepers.py --without-asking'

section "29.8 A rule that nobody checks"
run 'python rules.py'

section "29.11 Proving it"
run 'python -m pytest -q'

section "Break it on purpose"
run 'python rename.py'
run 'python torn.py'

section "Your own piece"
run 'python yours.py sample/first_try.py'
run 'python yours.py sample/how_old.py'

section "Second reading A. Tools that think they are at Amazon"
run 'python other_tools.py boto'
run 'python other_tools.py duck'
