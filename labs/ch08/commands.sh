#!/usr/bin/env bash
# Chapter 8 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch08 folder, with the environment of section 8.9 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 NO_COLOR=1

# The first half of the chapter types python3. In Git Bash on Windows, an environment has only python.
if [ -x "${VIRTUAL_ENV:-}/Scripts/python.exe" ]; then
    python3() { python "$@"; }
fi

run() {
    # Print the command as you would type it, then run it.
    # In an error, Python gives a file's whole path. The folder is left out here,
    # because it is different on every computer.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | sed "s#$PWD/##"
    printf '\n'
}

prompt() {
    # Play one session at the Python prompt.
    python3 play.py "prompts/$1.txt"
    printf '\n'
}

section() { printf '==== %s ====\n\n' "$1"; }

section "8.3 Names and values"
prompt names
prompt types

section "8.4 Keeping things together"
prompt lists
prompt dictionaries
prompt sets

section "8.5 Decisions and repetition"
prompt decisions
prompt counting
prompt while

section "8.6 A recipe with a name"
prompt functions

section "8.7 From the prompt to a file"
run 'cat hello.py'
run 'python3 hello.py'
run 'cat data/notes.csv'
run 'cut -d, -f3 data/notes.csv'
run 'python3 read_notes.py'
run 'python3 average.py data/cbn_sample.csv "US DOLLAR"'
run 'python3 average.py data/cbn_sample.csv EURO'

section "8.8 When it stops"
run 'python3 wrong_key.py; echo $?'
run 'python3 average.py data/cbn_samples.csv "US DOLLAR"'
run 'python3 average.py data/cbn_sample.csv "us dollar"'

section "8.9 Two tools"
run 'python ask.py; echo $?'
run 'python same_question.py'

section "8.10 Prove it"
run 'python check.py; echo $?'
run 'python check.py answers; echo $?'

section "Lab 8"
run 'python tally.py data/cbn_sample.csv'
run 'python tally.py data/cbn_short.csv'

section "Break it on purpose"
run 'cat broken_indent.py'
run 'python3 broken_indent.py; echo $?'
prompt wrong_type
prompt changing

section "Second reading A. Two names, one list"
prompt two_names

section "Second reading B. Better ways to loop"
prompt looping
