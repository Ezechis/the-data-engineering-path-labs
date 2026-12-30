#!/usr/bin/env bash
# Get the project as it stood at the end of a lab, with its data, and check it.
#
#     bash start_after.sh 14                  the project after Lab 14, in ~/naija-markets
#     bash start_after.sh 14 ~/other-folder   the same, somewhere else
#
# It never touches a project that is there already. The labs are 7 to 45.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
labs=$(dirname "$here")
lab=${1:-}
home=${2:-$HOME/naija-markets}

if ! [[ "$lab" =~ ^[0-9]+$ ]] || [ "$lab" -lt 7 ] || [ "$lab" -gt 45 ]; then
    echo "Which lab? For example: bash start_after.sh 14" >&2
    exit 2
fi
if [ -e "$home" ]; then
    echo "$home is there already, and nothing was changed." >&2
    echo "To keep it under another name:  mv $home $home-mine" >&2
    exit 1
fi

number=0
step() { number=$((number + 1)); echo "$number. $1"; }

step "The programs and the pages"
git clone -q --single-branch -b "after-ch$(printf %02d "$lab")" "$here/naija-markets.bundle" "$home"
cd "$home"
git branch -q -M main
git remote remove origin
[ "$lab" -ge 8 ] || { echo "Done: $home"; exit 0; }

step "The data that is not in Git"
mkdir -p raw work
cp "$labs/ch08/data/cbn_sample.csv" work/
if [ "$lab" -ge 10 ] && [ "$lab" -lt 25 ]; then
    cp "$labs"/ch12/project/saved/cbn_2026-12-2*.csv work/
fi

if [ "$lab" -ge 9 ]; then
    step "An environment of its own (this takes a minute or two)"
    python=python3
    "$python" -c "import venv" 2> /dev/null || python=python
    "$python" -m venv .venv
    if [ -f .venv/Scripts/activate ]; then source .venv/Scripts/activate; else source .venv/bin/activate; fi
    wanted=requirements.txt
    [ -f requirements-dev.txt ] && wanted=requirements-dev.txt
    python -m pip install -q --disable-pip-version-check -r "$wanted"
fi

# Ask the bank for a list, once. If it does not answer, take the saved piece of it.
list() {    # list <name> <program that fetches it> <saved copy>
    if python $2; then return; fi
    echo "   The bank did not answer, so this is the saved list. It is much shorter."
    if [ "$lab" -ge 25 ]; then python src/land.py keep "$1" 2026-12-26 "$3"; else cp "$3" "raw/$1.json"; fi
}

if [ "$lab" -ge 12 ] && [ "$lab" -lt 25 ]; then
    mkdir -p raw/brokerage
    cp "$labs"/ch12/data/*.csv raw/brokerage/
    if [ "$lab" -ge 13 ]; then cp "$labs/ch13/data/orders.csv" raw/brokerage/; fi
    if [ "$lab" -ge 14 ]; then list cbn_history src/cbn_history.py "$labs/ch14/project/saved/cbn_history.json"; fi
    if [ "$lab" -ge 23 ]; then list cbn_inflation src/cbn_inflation.py "$labs/ch23/project/saved/cbn_inflation.json"; fi
    if [ "$lab" -ge 24 ]; then cp -r "$labs/ch24/project/price_lists" raw/; fi
fi
if [ "$lab" -ge 25 ]; then
    rm raw/arrived.csv      # Ada's register. Yours begins here, with your own files
    for name in clients securities trades; do python src/land.py keep $name 2026-02-02 "$labs/ch12/data/$name.csv"; done
    python src/land.py keep orders 2026-02-02 "$labs/ch13/data/orders.csv"
    for file in "$labs"/ch24/project/price_lists/*.csv; do python src/land.py keep price_lists "$(basename "$file" .csv)" "$file"; done
    if [ "$lab" -ge 30 ]; then
        python src/land.py keep clients 2026-10-01 "$labs/ch30/data/clients.csv"
        for name in trades branches trade_branch contract_notes; do python src/land.py keep $name 2026-12-24 "$labs/ch30/data/$name.csv"; done
    fi
    if [ "$lab" -ge 31 ]; then
        python src/land.py keep opening_holdings 2026-01-02 "$labs/ch31/data/opening_holdings.csv"
        for name in month_ends public_holidays; do python src/land.py keep $name 2026-12-24 "$labs/ch31/data/$name.csv"; done
    fi
    if [ "$lab" -ge 32 ]; then
        for day in 2026-04-01 2026-07-01; do python src/land.py keep clients $day "$labs/ch32/data/clients/$day.csv"; done
        python src/land.py keep slips 2026-12-24 "$labs/ch32/data/slips.csv"
    fi
    if [ "$lab" -ge 34 ]; then
        python src/land.py keep public_holidays 2027-01-04 "$labs/ch34/project/public_holidays.csv"
        step "The office in ~/office, evening by evening"
        [ -e ~/office/office.py ] || { mkdir -p ~/office; cp -r "$labs"/ch34/{office.py,data} ~/office/; }
        clock() { (cd ~/office && python office.py until "2027-$1 17:00"); }
        case $lab in 34) last=0108 ;; 35) last=0115 ;; 36 | 37) last=0122 ;; 38 | 39) last=0129 ;; 40) last=0201 ;; *) last=0216 ;; esac
        if [ "$lab" -ge 40 ]; then cp "$labs/ch40/project/saved.csv" ~/office/data/
        elif [ "$lab" -ge 38 ]; then cp "$labs/ch38/project/saved.csv" ~/office/data/; fi
        clock 01-04 && python src/take_in.py everything
        for day in 01-{05,06,07,08,11,12,13,14,15,18,19,20,21,22,25,26,27,28,29} 02-01 02-15 02-16; do
            if [ "$((10#${day/-/}))" -gt "$((10#$last))" ]; then break; fi
            clock $day && bash ask_office.sh > /dev/null
            case $day in 01-08 | 01-15 | 01-22 | 01-29) python src/take_in.py everything ;; esac    # Friday
        done
    fi
    if [ "$lab" -ge 37 ]; then
        step "The exchange's lists in ~/exchange, one for each day"
        mkdir -p ~/exchange
        for day in 01-{18,19,20,21,22,25,26,27,28,29} 02-01; do
            if [ "$((10#${day/-/}))" -gt "$((10#$last))" ]; then break; fi
            [ -e ~/exchange/2027-$day.csv ] || python "$labs/ch37/exchange.py" 2027-$day 1 ~/exchange/2027-$day.csv > /dev/null
            python src/market.py take ~/exchange/2027-$day.csv > /dev/null
            case $day in 01-2[5-9]) touch ~/exchange/2027-$day.csv.done ;; esac
        done
    fi
    list cbn_history "src/fetch_list.py cbn_history" "$labs/ch14/project/saved/cbn_history.json"
    list cbn_inflation "src/fetch_list.py cbn_inflation" "$labs/ch23/project/saved/cbn_inflation.json"
    git add raw/arrived.csv
    git commit -q -m "Begin with my own copies of the files" || echo "   Commit raw/arrived.csv yourself, once Git knows who you are (section 7.3)."
fi

if [ "$lab" -eq 12 ]; then
    step "The database"
    cat sql/clients.sql sql/trades.sql sql/rates.sql sql/load.sql | duckdb work/markets.duckdb
elif [ "$lab" -ge 13 ]; then
    step "The database"
    bash make_db.sh
fi
if [ "$lab" -ge 28 ]; then python src/share.py; fi

if [ "$lab" -ge 38 ]; then
    step "An environment for the foreman (this takes a few minutes)"
    "$python" -m venv .venv-dagster
    tools=.venv-dagster/bin
    [ -d $tools ] || tools=.venv-dagster/Scripts
    $tools/python -m pip install -q --disable-pip-version-check -r requirements-dagster.txt
fi

if [ "$lab" -ge 9 ]; then
    step "The tests"
    python -m pytest -q
fi
if [ "$lab" -ge 38 ]; then bash flow/foreman.sh test; fi
if [ "$lab" -ge 39 ]; then
    step "The shared copy, with its gate"
    shared=~/shared/naija-markets.git
    if [ -e $shared ]; then
        echo "   $shared is there already, and nothing in it was changed"
    else
        mkdir -p ~/shared
        git init -q --bare -b main $shared
        git remote add shared $shared
        git push -q shared main $(git tag)
        cp check.sh $shared/hooks/
        cp gate.sh $shared/hooks/pre-receive
        chmod +x $shared/hooks/pre-receive
    fi
fi
echo "Done: $home"
if [ "$lab" -ge 10 ]; then echo "Your settings are never in Git. If a chapter asks for them:  cp .env.example .env"; fi
if [ "$lab" -ge 9 ]; then echo "Switch its environment on:  cd $home, and then source .venv/bin/activate"; fi
