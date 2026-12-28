#!/usr/bin/env bash
# Chapter 7 lab: the chapter's Git session, with what it prints.
#
# Run from the labs/ch07 folder:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt
#
# Names, dates and pages are fixed here, so every commit gets exactly the code
# that the book prints. Section 7.10 explains why that is possible.
#
# It works in a temporary folder, ignores your own Git settings, and never
# touches your project. It needs Git 2.32 or later.

set -u
here="$(cd "$(dirname "$0")" && pwd)" || exit 1

export LC_ALL=C TZ=UTC GIT_PAGER=cat
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null

work="$(mktemp -d)"
trap 'cd /; rm -rf "$work"' EXIT

run() {
    # Print the command as you would type it, then run it.
    printf '$ %s\n' "$1"
    eval "$1"
    printf '\n'
}

section() { printf '==== %s ====\n\n' "$1"; }

at() { export GIT_AUTHOR_DATE="$1+0100" GIT_COMMITTER_DATE="$1+0100"; }

be() {
    # Whose hands are on the keyboard: be NAME EMAIL
    export GIT_AUTHOR_NAME="$1" GIT_AUTHOR_EMAIL="$2"
    export GIT_COMMITTER_NAME="$1" GIT_COMMITTER_EMAIL="$2"
}

change() {
    # Stands in for nano: change FILE "old words" "new words"
    printf '(In nano, in %s: change "%s" to "%s")\n\n' "$1" "$2" "$3"
    sed "s/$2/$3/" "$1" > "$1.new" && mv "$1.new" "$1"
}

add_after() {
    # Stands in for nano: add_after FILE "a line that starts with" "the new line"
    printf '(In nano, in %s: add the line "%s")\n\n' "$1" "$3"
    awk -v start="$2" -v line="$3" '{ print } index($0, start) == 1 { print line }' "$1" > "$1.new" && mv "$1.new" "$1"
}

remove_line() {
    printf '(In nano, in %s: the line that starts "%s" is deleted by accident)\n\n' "$1" "$2"
    awk -v start="$2" 'index($0, start) != 1' "$1" > "$1.new" && mv "$1.new" "$1"
}

be "Ada Okafor" "ada@example.com"
git init -q -b main "$work/rate-page"
# Make the page afresh. A copy from a Windows drive can arrive marked as a program,
# and Git records that mark, so every code would be different.
cat "$here/practice/rates.md" > "$work/rate-page/rates.md"
cd "$work/rate-page" || exit 1

section "7.4 Your first commit"
run 'cat rates.md'
run 'git status'
run 'git add rates.md'
run 'git status'
at 2025-01-13T09:00:00
run 'git commit -m "Describe the exchange rate we use"'
run 'git status'
run 'git log'

section "7.5 See what changed"
add_after rates.md "- Currencies" "- Weekends: use Friday's rate"
run 'git status --short'
run 'git diff'
run 'git add rates.md'
at 2025-01-13T09:30:00
run 'git commit -m "Say what to do at weekends"'
change rates.md "central rate" "selling rate"
run 'git diff'
run 'git add rates.md'
at 2025-01-16T08:45:00
run 'git commit -m "Use the selling rate" -m "The sales desk asked for the price a client pays."'
run 'git log --oneline'
second="$(git rev-parse --short HEAD~1)"
third="$(git rev-parse --short HEAD)"
run "git show $third"

section "7.6 Three ways back"
remove_line rates.md "- Source"
run 'git status --short'
run 'git restore rates.md'
run 'git status --short'
run "git show $second:rates.md"
at 2025-01-16T11:20:00
run "git revert --no-edit $third"
run 'git log --oneline'
run 'cat rates.md'

section "7.7 Try something without touching the good copy"
run 'git switch -c add-euro'
change rates.md "US dollar" "US dollar, euro"
run 'git add rates.md'
at 2025-01-17T10:00:00
run 'git commit -m "Keep a rate for the euro as well"'
run 'git switch main'
run 'grep Currencies rates.md'
run 'git branch'
run 'git merge add-euro'
run 'grep Currencies rates.md'
run 'git branch -d add-euro'

section "7.8 What never goes in"
cd "$work" || exit 1
run 'git init -q -b main leak'
run 'cd leak'
run 'echo "not-a-real-password" > password.txt'
run 'git add password.txt'
at 2025-01-17T14:00:00
run 'git commit -q -m "Add the settings"'
run 'git rm -q password.txt'
at 2025-01-17T14:01:00
run 'git commit -q -m "Remove the password"'
run 'ls'
run 'git show HEAD~1:password.txt'
run 'echo "password*" > .gitignore'
run 'echo "a-new-password" > password.txt'
run 'git status --short'
run 'git check-ignore -v password.txt'
cd "$work/rate-page" || exit 1

section "7.9 Share it"
run 'git init -q --bare -b main ../shared.git'
run 'git remote add origin ../shared.git'
run 'git push -q -u origin main'
be "Tunde Bello" "tunde@example.com"
run 'cd ..'
run 'git clone -q shared.git tunde'
run 'cd tunde'
run 'git config user.name "Tunde Bello"'
run 'git config user.email "tunde@example.com"'
run 'git log --oneline -n 2'
change rates.md "Kept by: Ada" "Kept by: Ada and Tunde"
at 2025-01-20T09:10:00
run 'git add rates.md'
run 'git commit -q -m "Tunde helps to keep this page"'
run 'git push -q'
be "Ada Okafor" "ada@example.com"
run 'cd ../rate-page'
run 'git pull -q'
run 'git log -n 3 --format="%h  %an  %s"'

section "7.10 Prove it"
run 'git status'
run 'git rev-parse HEAD'
run 'cd ../tunde'
run 'git rev-parse HEAD'
run 'cd ../rate-page'

section "Break it on purpose"
run 'echo "An hour of work" >> rates.md'
run 'git restore rates.md'
run 'grep -c "An hour of work" rates.md'
run 'cd ..'
run 'git status; echo $?'
be "Tunde Bello" "tunde@example.com"
run 'cd tunde'
run 'echo "2025-01-01: closed, New Year" > holidays.md'
run 'git add holidays.md'
at 2025-01-21T09:00:00
run 'git commit -q -m "List the days with no rate"'
run 'git push -q'
be "Ada Okafor" "ada@example.com"
run 'cd ../rate-page'
change rates.md "euro" "euro, pound"
run 'git add rates.md'
at 2025-01-21T09:05:00
run 'git commit -q -m "Keep a rate for the pound as well"'
run 'git push 2>&1 | head -n 2'
at 2025-01-21T09:10:00
run 'git pull -q --no-rebase --no-edit'
run 'git push -q'
run 'git log --oneline --graph -n 4'

section "Second reading A. Two people, one line"
run 'git switch -q -c holidays'
change rates.md "Weekends: use Friday's rate" "Weekends and holidays: use the last rate before them"
at 2025-01-22T09:00:00
run 'git commit -q -a -m "Cover holidays too"'
run 'git switch -q main'
change rates.md "use Friday's rate" "use Friday's rate, and say so"
at 2025-01-22T09:30:00
run 'git commit -q -a -m "Say so when the rate is an old one"'
run 'git merge holidays'
run 'cat rates.md'
printf '(In nano, in rates.md: keep one line that says both things, and delete the three marker lines)\n\n'
awk '/^<<<<<<< /{ print "- Weekends and holidays: use the last rate before them, and say so"; skip = 1 }
     !skip { print }
     /^>>>>>>> /{ skip = 0 }' rates.md > rates.new && mv rates.new rates.md
run 'git add rates.md'
at 2025-01-22T09:40:00
run 'git commit -q -m "Merge the two rules about old rates"'
run 'git log --oneline --graph -n 4'

section "Second reading B. A fingerprint of the whole history"
run 'git cat-file -p HEAD~1'
run 'git log --oneline -n 1'
at 2025-01-22T09:40:01
run 'git commit -q --amend --no-edit'
run 'git log --oneline -n 1'

section "Second reading C. Lost and found"
run 'echo "- Checked on: the first Monday of each month" >> rates.md'
at 2025-01-23T09:00:00
run 'git commit -q -a -m "Say when the page is checked"'
run 'git log --oneline -n 2'
run 'git reset --hard HEAD~1'
run 'git log --oneline -n 1'
run 'git reflog -n 2'
lost="$(git rev-parse --short 'HEAD@{1}')"
run "git reset --hard $lost"
run 'tail -n 1 rates.md'
