#!/usr/bin/env bash
# Chapter 6 lab: the chapter's commands, in order, with what they print.
#
# Run from the labs/ch06 folder:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# If diff prints nothing, your computer printed exactly what the book prints.
# The README lists the few differences to expect on a Mac.

set -u
cd "$(dirname "$0")" || exit 1

# Count characters the same way on every computer. Ubuntu and Debian have
# C.UTF-8. A Mac may not, and then US English in UTF-8 does the same job here.
if locale -a 2>/dev/null | grep -qi '^C\.utf-\{0,1\}8$'; then
    export LC_ALL=C.UTF-8
else
    export LC_ALL=en_US.UTF-8
fi

# A Mac calls the fingerprint command by another name.
if ! command -v sha256sum >/dev/null 2>&1; then
    sha256sum() { shasum -a 256 "$@"; }
fi

run() {
    # Print the command as you would type it, then run it.
    printf '$ %s\n' "$1"
    eval "$1"
    printf '\n'
}

section() { printf '==== %s ====\n\n' "$1"; }

section "6.5 Look before you load"
run "head -n 3 data/cbn_sample.csv"
run "wc -l data/cbn_sample.csv"
run "tail -n +2 data/cbn_sample.csv | wc -l"

section "6.6 What a file holds"
run "cat data/naira.txt"
run "iconv -f WINDOWS-1252 -t UTF-8 data/naira.txt"
run "wc -m data/naira.txt"
run "wc -c data/naira.txt"
run "od -An -tx1z data/naira.txt"

section "6.7 The sixteen bytes"
run "wc -c data/cbn_sample.csv data/cbn_sample_excel.csv"
run "head -n 1 data/cbn_sample.csv | od -An -tx1z"
run "head -n 1 data/cbn_sample_excel.csv | od -An -tx1z"
run "file data/cbn_sample.csv data/cbn_sample_excel.csv data/naira.txt"

section "6.8 Small tools, joined together"
run "head -n 3 data/ngx_sample.csv"
run "tail -n +2 data/ngx_sample.csv | wc -l"
run "tail -n +2 data/ngx_sample.csv | cut -d, -f2 | sort | uniq -c"
run "tail -n +2 data/ngx_sample.csv | sort | uniq -d"
run "grep -c ',0\$' data/ngx_sample.csv"
run "grep ',0\$' data/ngx_sample.csv | cut -d, -f2 | sort | uniq -c"
run "grep 'US DOLLAR' data/cbn_sample.csv > dollars.csv"
run "wc -l dollars.csv"
run "grep 'US DOLLAR' data/cbn_sample.csv > dollars.csv"
run "wc -l dollars.csv"
run "grep 'US DOLLAR' data/cbn_sample.csv >> dollars.csv"
run "wc -l dollars.csv"
run "rm dollars.csv"

section "6.9 Did it work?"
run "grep -q 'EURO' data/cbn_sample.csv; echo \$?"
run "grep -q 'RAND' data/cbn_sample.csv; echo \$?"
run "wc -l data/rates.csv; echo \$?"
run "wc -l data/rates.csv > count.txt"
run "wc -c count.txt"
run "wc -l data/rates.csv > count.txt 2>&1"
run "cat count.txt"
run "rm count.txt"

section "6.10 Put the file right, and prove it"
run "printf '1546.70' | sha256sum | cut -c1-16"
run "printf '1546.71' | sha256sum | cut -c1-16"
run "sha256sum data/cbn_sample.csv data/cbn_sample_excel.csv | cut -c1-16"
run "tail -c +4 data/cbn_sample_excel.csv | tr -d '\\r' > repaired.csv"
run "wc -c repaired.csv"
run "cmp data/cbn_sample.csv repaired.csv; echo \$?"
run "sha256sum data/cbn_sample.csv repaired.csv | cut -c1-16"
run "rm repaired.csv"

section "Break it on purpose"
run "cp data/cbn_sample.csv mine.csv"
run "sort mine.csv > mine.csv"
run "wc -c mine.csv"
run "rm mine.csv"
run "iconv -f WINDOWS-1252 -t UTF-8 data/naira.txt > saved.txt"
run "wc -c saved.txt"
run "od -An -tx1z saved.txt"
run "iconv -f UTF-8 -t WINDOWS-1252 saved.txt | cmp - data/naira.txt; echo \$?"
run "rm saved.txt"

section "Second reading B. Names that hold a value"
run "city=Lagos"
run "echo \"\$city\""
run "bash -c 'echo \"The new program sees [\$city]\"'"
run "export city"
run "bash -c 'echo \"The new program sees [\$city]\"'"

section "Second reading C. Sorting numbers as words, and files that are not text"
run "tail -n +2 data/cbn_sample.csv | sort -t, -k3,3 | tail -n 1"
run "tail -n +2 data/cbn_sample.csv | sort -t, -k3,3 -g | tail -n 1"
run "file data/cbn_sample.csv.gz"
run "gzip -dc data/cbn_sample.csv.gz | head -n 3"
