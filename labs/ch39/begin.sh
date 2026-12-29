#!/usr/bin/env bash
# Begin again. Three folders are made here, as if they stood on three computers:
#     ada/          Ada's laptop
#     shared.git    the shared copy
#     night/        the small computer in the cupboard, which does the work of the night
#
#     bash begin.sh           everything as it was on Friday, for section 39.1
#     bash begin.sh 39.7      everything as it is at the beginning of that section: 39.3, 39.5, 39.6, 39.7 or 39.9
set -euo pipefail
at="${1:-39.1}"
case "$at" in 39.1 | 39.3 | 39.5 | 39.6 | 39.7 | 39.9) ;; *) echo "Say 39.1, 39.3, 39.5, 39.6, 39.7 or 39.9" >&2; exit 2 ;; esac
export GIT_AUTHOR_DATE="2027-01-22T15:00:00+0100" GIT_COMMITTER_DATE="2027-01-22T15:00:00+0100"

change() {
    # Do what a hand would do in nano: in file $1, put $3 in the place of $2.
    sed "s/$2/$3/" "$1" > "$1.new" && cat "$1.new" > "$1" && rm "$1.new"
}

ready() {
    # Is this the section that was asked for? Then leave the rest to the reader.
    if [ "$at" = "$1" ]; then echo "ada, shared.git and night are ready, for section $at"; exit 0; fi
}

rm -rf ada night shared.git
git init -q --bare -b main shared.git
cp -r firm ada
cd ada
git init -q -b main
git config user.name "Ada Okafor"
git config user.email "ada@example.com"
git config core.autocrlf false
git add .
git commit -q -m "Say what each branch earns"
git remote add origin ../shared.git
git push -q -u origin main
git clone -q ../shared.git ../night
ready 39.1

change src/commission.py '"1.00"' '"0.90"'
git commit -q -a -m "The commission in the branches goes down to 0.9 per cent"
git revert --no-edit HEAD > /dev/null
git push -q
git -C ../night pull -q
ready 39.3

cp ../better/test_commission.py ../better/test_month.py tests/
git add tests
git commit -q -m "Test the commission against the agreement, and not against itself"
ready 39.5

cp ../better/test_january_stays.py tests/
cp ../dated/commission.py src/
cp ../dated/rates.csv data/
ready 39.6

cp ../check.sh .
git add .
git commit -q -m "Each rate has the day from which it counts"
awk '{ print } $0 == "!data/trades.csv" { print "!data/rates.csv" }' .gitignore > ../new.txt
cat ../new.txt > .gitignore && rm ../new.txt
git add .
git commit -q -m "The rates belong into Git"
git push -q
ready 39.7

cp ../check.sh ../shared.git/hooks/check.sh
cp ../gate.sh ../shared.git/hooks/pre-receive
chmod +x ../shared.git/hooks/pre-receive
change data/rates.csv 'a branch,1.00' 'a branch,0.90'
git commit -q -a -m "Only one number"
git revert --no-edit HEAD > /dev/null
git push -q
ready 39.9
