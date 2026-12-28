#!/usr/bin/env bash
# Chapter 6 lab: is the project folder in order?
#
#     bash check_project.sh                  looks at ~/naija-markets
#     bash check_project.sh /some/folder     looks somewhere else
#
# Changes nothing. Exits with 0 if nothing failed and 1 otherwise.

set -u
project="${1:-$HOME/naija-markets}"
failures=0

pass() { printf 'PASS  %s\n' "$1"; }
warn() { printf 'WARN  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1"; failures=$((failures + 1)); }

fingerprints() {
    # A Mac calls this command by another name.
    if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi
}

if ! cd "$project" 2>/dev/null; then
    fail "there is no folder $project; Part C of the lab makes it"
    exit 1
fi
printf 'Looking in %s\n\n' "$(pwd)"

for page in source-inventory table-design first-questions; do
    file="docs/$page.md"
    if [ ! -s "$file" ]; then
        fail "$file is missing or empty"
    elif [ "$(tr -cd '\r' < "$file" | wc -c)" -gt 0 ]; then      # keep only carriage returns, and count them
        fail "$file has carriage returns in it (section 6.7)"
    else
        pass "$file"
    fi
done

if [ -s docs/source-inventory.md ]; then
    gaps="$(grep -c ': [.][.][.]$' docs/source-inventory.md)"
    if [ "$gaps" -eq 0 ]; then
        pass "the inventory has no gaps left"
    else
        warn "the inventory still has $gaps lines marked ... to fill in"
    fi
fi

if [ ! -s docs/fingerprints.txt ]; then
    fail "docs/fingerprints.txt is missing or empty"
elif fingerprints -c docs/fingerprints.txt >/dev/null 2>&1; then
    pass "every page matches its fingerprint"
else
    fail "a page has changed since you took its fingerprint; sha256sum -c names it"
fi

if [ "$failures" -eq 0 ]; then
    printf '\nYour project is in order.\n'
    exit 0
fi
printf '\n%d to fix.\n' "$failures"
exit 1
