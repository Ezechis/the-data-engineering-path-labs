#!/usr/bin/env bash
# Chapter 39 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch39 folder, with the environment of Lab 37 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
NARROW="$NARROW;s/ +\$//"                      # what comes from a shared copy ends with spaces, on some computers
NARROW="$NARROW;s/^   [0-9a-f]{7}\.\.[0-9a-f]{7}  main/   xxxxxxx..xxxxxxx  main/"     # the codes of two commits are new each time

here() { printf '$ cd %s\n\n' "$1"; cd "$1" || exit 1; }

section "39.1 Only one number"
run 'bash begin.sh'
here ada
run 'python src/month.py 2027-01'
run 'grep "^USUAL" src/commission.py'
note 'In nano, in src/commission.py: change "1.00" to "0.90"'
sed -i 's/"1.00"/"0.90"/' src/commission.py
run 'python -m pytest -q'
run 'git commit -q -a -m "The commission in the branches goes down to 0.9 per cent"'
run 'git push -q'
here ../night
run 'git pull -q'
run 'python src/month.py 2027-01'
here ../ada
run 'git revert --no-edit HEAD > revert.txt; rm revert.txt'
run 'git push -q'
here ../night
run 'git pull -q; python src/month.py 2027-01 | tail -n 1'

section "39.3 A test that cannot fail"
here ../ada
run 'python ../try_to_break.py .'
run 'cp ../better/test_commission.py ../better/test_month.py tests/'
run 'python -m pytest -q'
run 'python ../try_to_break.py .'
run 'git add tests; git commit -q -m "Test the commission against the agreement, and not against itself"'

section "39.5 A mistake becomes a test"
run 'cp ../better/test_january_stays.py tests/'
run 'python -m pytest -q --tb=short tests/test_january_stays.py'
run 'cp ../dated/commission.py src/; cp ../dated/rates.csv data/; cat data/rates.csv'
run 'python -m pytest -q'
run 'python src/month.py 2027-01 | tail -n 1'
run 'python ../try_to_break.py .'

section "39.6 It works on my computer"
run 'cp ../check.sh .; git add .; git status --short'
run 'git commit -q -m "Each rate has the day from which it counts"'
run 'bash check.sh; echo "exit code $?"'
run 'git status --short --ignored data'
note 'In nano, in .gitignore: write !data/rates.csv under !data/trades.csv'
sed -i 's#^!data/trades.csv$#&\n!data/rates.csv#' .gitignore
run 'git add .; git commit -q -m "The rates belong into Git"'
run 'bash check.sh; echo "exit code $?"'
run 'git push -q'

section "39.7 A gate that insists"
run 'cp ../check.sh ../shared.git/hooks/check.sh'
run 'cp ../gate.sh ../shared.git/hooks/pre-receive; chmod +x ../shared.git/hooks/pre-receive'
note 'In nano, in data/rates.csv: change 1.00 to 0.90'
sed -i 's/a branch,1.00/a branch,0.90/' data/rates.csv
run 'git commit -q -a -m "Only one number"'
run 'git push'
run 'git revert --no-edit HEAD > revert.txt; rm revert.txt'
run 'git push -q'

section "39.9 From main to the night, and back again"
run 'git tag 2027-02-01; git push -q origin 2027-02-01'
here ../night
run 'git fetch -q; git switch -q --detach 2027-02-01; git log -1 --format="%d %s"'
run 'python src/month.py 2027-01 | tail -n 1'

section "39.10 Proving it"
here ..
run 'python at_the_gate.py'
run 'git -C shared.git log --format="%an: %s"'
run 'python -m pytest -q'

section "Three questions of your own"
here ada
run 'git pull -q'
note 'In nano, in src/month.py: let line["client_no"] and line["branch"] change places'
sed -i 's/line\["client_no"\], line\["branch"\]/line["branch"], line["client_no"]/' src/month.py
run 'git commit -q -a -m "Two columns have changed places"; bash check.sh'
run 'python src/month.py 2027-01 | head -n 3'
run 'cp ../better/test_read.py tests/; python -m pytest -q --tb=no'
run 'git checkout -q HEAD~1 -- src/month.py; python -m pytest -q --tb=no'
here ..

section "Your own piece"
run 'python yours.py sample/first_try.py'
run 'python yours.py sample/test_settled.py'

section "Break it on purpose 1. A gate in your own garden"
run 'bash begin.sh'
here ada
run 'cp ../better/test_january_stays.py tests/'
run 'printf "#!/usr/bin/env bash\npython -m pytest -q --tb=no\n" > .git/hooks/pre-commit; chmod +x .git/hooks/pre-commit'
run 'git add .; git commit -q -m "In a hurry"; echo "exit code $?"'
run 'git commit -q --no-verify -m "In a hurry"; echo "exit code $?"'
here ..

section "Break it on purpose 2. It says NO, and opens"
run 'cp check.sh shared.git/hooks/; cp gate.sh shared.git/hooks/pre-receive; chmod +x shared.git/hooks/pre-receive'
run "sed -i -e 's/ || {.*/ | tail -n 2/' -e 's/ -euo pipefail/ -eu/' shared.git/hooks/pre-receive; tail -n 5 shared.git/hooks/pre-receive"
here ada
run 'git push; echo "exit code $?"'
here ..

section "Second reading A. The test that sometimes fails"
run 'python sometimes.py'
run 'bash begin.sh'
