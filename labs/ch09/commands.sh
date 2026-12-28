#!/usr/bin/env bash
# Chapter 9 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch09 folder, with the environment of section 9.8 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# It works on a copy of this folder, so the mistakes it makes do not touch yours.

set -u
cd "$(dirname "$0")" || exit 1
COPY="$(mktemp -d)"
trap 'rm -rf "$COPY"' EXIT
cp -r ratesparser tests answers prompts data ./*.py ./*.ini "$COPY"
cp ratesparser/parse.py "$COPY/parse.original"
cd "$COPY" || exit 1

export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 NO_COLOR=1 COLUMNS=80
export PYTEST_ADDOPTS="-p no:cacheprovider"

NARROW=''
# The first half of the chapter types python3. In Git Bash on Windows, an environment has only python.
if [ -x "${VIRTUAL_ENV:-}/Scripts/python.exe" ]; then
    python3() { python "$@"; }
    # There, pytest leaves the last column of the window empty.
    export COLUMNS=81
    NARROW='s/ \[100%\]$/[100%]/'
fi

run() {
    # Print the command as you would type it, then run it. Three things are left out,
    # because they are different on every computer: the folder in an error, the time
    # that pytest took, and the reason it prints after a failed test's name, which it
    # cuts to fit the window.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | sed -E -e "s#$PWD/##" -e 's/(passed|failed) in [0-9.]+s( \([0-9:]+\))?$/\1/' \
        -e 's/^(FAILED [^ ]+) - .*/\1/' -e '/^(FAILED|tests)/s#\\#/#g' -e "$NARROW"
    printf '\n'
}

prompt() {
    # Play one session at the Python prompt.
    python3 play.py "prompts/$1.txt"
    printf '\n'
}

note() { printf '(%s)\n\n' "$1"; }
section() { printf '==== %s ====\n\n' "$1"; }
mend() { cp parse.original ratesparser/parse.py; }

section "9.1 The report that never stops"
run 'python3 quiet_average.py data/bad_rates.csv; echo $?'
run 'cat data/bad_rates.csv'

section "9.3 Exact money, real dates"
prompt money
prompt rounding
prompt dates

section "9.4 A row with a shape"
prompt shape

section "9.5 Refuse, and say why"
run 'python3 one_rate.py; echo $?'
prompt trying

section "9.6 A whole file"
prompt mark
run 'python3 -m ratesparser data/cbn_sample.csv; echo $?'
run 'python3 -m ratesparser data/cbn_sample_excel.csv'
run 'python3 -m ratesparser data/bad_rates.csv; echo $?'

section "9.7 A package"
run 'python3 -m ratesparser data/cbn_sample.csv --currency "us dollar"'
run 'python3 -m ratesparser data/cbn_sample.csv --currency naira; echo $?'
run 'python3 list_problems.py data/bad_rates.csv; echo $?'

section "9.9 Tests"
run 'python -m pytest -q'
note 'In nano, in ratesparser/summary.py: change sum(rates) / len(rates) to sum(rates[:2]) / 2'
cp ratesparser/summary.py summary.original
sed 's|sum(rates) / len(rates)|sum(rates[:2]) / 2|' summary.original > ratesparser/summary.py
run 'python -m pytest -q --tb=short'
cp summary.original ratesparser/summary.py

section "9.10 Messages for the night"
run 'python -m ratesparser data/cbn_sample.csv --verbose > averages.txt'
run 'cat averages.txt'

section "Lab 9, Part B. A rule of your own"
note 'Write the test, in tests/test_duplicates.py'
cp answers/test_duplicates.py tests/
run 'python -m pytest -q --tb=no'
note 'Write the rule, in ratesparser/parse.py'
cp answers/parse.py ratesparser/parse.py
run 'python -m pytest -q'
rm tests/test_duplicates.py
mend

section "Break it on purpose"
note 'Mistake 1. Go through a float'
python break_it.py floats
run 'python -m pytest -q --tb=no'
run 'python -m ratesparser data/cbn_sample.csv --currency euro'
mend
note 'Mistake 2. Forget the mark at the front of the file'
python break_it.py encoding
run 'python -m pytest -q --tb=no'
run 'python -m ratesparser data/cbn_sample_excel.csv'
mend
note 'Mistake 3. Pass over what is wrong'
python break_it.py quiet
run 'python -m ratesparser data/bad_rates.csv; echo $?'
run 'python -m pytest -q --tb=no'
mend

section "Second reading A. Why a float cannot keep 0.1"
prompt tenths

section "Second reading B. Which way to round a half"
prompt halves
