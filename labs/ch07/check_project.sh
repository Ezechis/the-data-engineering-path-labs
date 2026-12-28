#!/usr/bin/env bash
# Chapter 7 lab: is your project safely under version control?
#
#     bash check_project.sh                  looks at ~/naija-markets
#     bash check_project.sh /some/folder     looks somewhere else
#
# It replaces Chapter 6's checker, because Git now does the work of the
# fingerprints. Changes nothing. Exits with 0 if nothing failed and 1 otherwise.

set -u
project="${1:-$HOME/naija-markets}"
failures=0

pass() { printf 'PASS  %s\n' "$1"; }
warn() { printf 'WARN  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1"; failures=$((failures + 1)); }

finish() {
    if [ "$failures" -eq 0 ]; then
        printf '\nYour project is in order.\n'
        exit 0
    fi
    printf '\n%d to fix.\n' "$failures"
    exit 1
}

if ! cd "$project" 2>/dev/null; then
    fail "there is no folder $project; Lab 6 makes it"
    finish
fi
printf 'Looking in %s\n\n' "$(pwd)"

if [ ! -d .git ]; then
    fail "this folder is not a repository yet; type git init here"
    finish
fi
pass "the folder is a Git repository"

if [ -n "$(git config user.name)" ] && [ -n "$(git config user.email)" ]; then
    pass "Git knows who you are"
else
    fail "Git does not know your name and e-mail address (section 7.3)"
fi

commits="$(git rev-list --count HEAD 2>/dev/null || echo 0)"
if [ "$commits" -ge 2 ]; then
    pass "commits: $commits"
else
    fail "commits: $commits; the lab makes at least 2"
fi

for page in README.md docs/source-inventory.md docs/table-design.md docs/first-questions.md; do
    if git ls-files --error-unmatch "$page" >/dev/null 2>&1; then
        pass "Git keeps $page"
    else
        fail "Git does not keep $page; use git add, then git commit"
    fi
done

if git ls-files --error-unmatch .gitignore >/dev/null 2>&1 &&
   git check-ignore -q .env && git check-ignore -q work/rates.csv; then
    pass "passwords and data are ignored"
else
    fail ".gitignore is missing, not committed, or does not cover .env and work/ (section 7.8)"
fi

# Look through every commit, because deleting a file does not take it out of the history.
risky="$(git log --all --format= --name-only 2>/dev/null |
    grep -iE '(^|/)(\.env|password[^/]*|[^/]*\.(pem|key|duckdb|parquet))$' | sort -u | head -n 3 | tr '\n' ' ')"
if [ -z "$risky" ]; then
    pass "no password file or data file in any commit"
else
    fail "these do not belong in Git, and are in its history: $risky(section 7.8)"
fi

if [ -e docs/fingerprints.txt ]; then
    warn "docs/fingerprints.txt is still here; Git has taken over its work"
fi

if [ -z "$(git status --porcelain 2>/dev/null)" ]; then
    pass "every change is committed"
else
    fail "some changes are not committed; git status names them"
fi

finish
