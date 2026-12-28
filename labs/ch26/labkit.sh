# What every commands.sh of Parts 3 and 4 shares. commands.sh reads this file first.
# It works on a copy of the lab's folder, so your own database is not touched.

COPY="$(mktemp -d)"
trap 'cd / && rm -rf "$COPY"' EXIT
cp -r ./* "$COPY"
cd "$COPY" || exit 1
rm -rf ./*.duckdb ./*.wal my_output.txt

export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 NO_COLOR=1 COLUMNS=80
export PYTEST_ADDOPTS="-p no:cacheprovider"
# DuckDB prints differently for an AI assistant. This lab prints what a person sees.
export DUCKDB_AGENT_MODE=0
DATABASE=brokerage.duckdb
NARROW=''
# In Git Bash on Windows, the environment's Python is called python, not python3.
if [ -x "${VIRTUAL_ENV:-}/Scripts/python.exe" ]; then
    python3() { python "$@"; }
    export COLUMNS=81
    NARROW='s/ \[100%\]$/[100%]/'
fi

sql() { duckdb "$DATABASE" -c "$1" 2>&1 | tr -d '\r'; }

begin_again() {
    # A new database, with the tables made and filled.
    rm -f "$DATABASE"
    cat tables.sql load.sql | duckdb "$DATABASE" 2>&1 | tr -d '\r'
}

part() {
    # The SQL of one numbered step of a file, without the line that names it.
    awk -v start="-- $2:" '/^-- (Step|Refused|Question) [0-9]+:/ { on = (index($0, start) == 1); next } on' "$1" |
        sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'
}

ask() {
    # Print one step as you would type it at DuckDB's prompt, then what DuckDB answers.
    local words
    words="$(part "$1" "$2")"
    printf '%s\n' "$words"
    sql "$words"
    printf '\n'
}

typed() {
    # Several statements in one visit to DuckDB, each followed by its answer.
    printf '(%s, %s)\n' "$1" "$2"
    # An error comes out before the line that caused it, because it is not kept in the pipe.
    # On your screen it comes after, so awk puts it back there.
    { printf '.echo on\n'; part "$1" "$2"; } | duckdb "$DATABASE" 2>&1 | tr -d '\r' |
        awk '/^[A-Za-z]+ Error: / { held = $0; next } { print } held && /;$/ { print held; held = "" } END { if (held) print held }'
    printf '\n'
}

run() {
    # Print a command as you would type it in the shell, then run it.
    printf '$ %s\n' "$1"
    eval "$1" 2>&1 | tr -d '\r' | sed -E -e "s#$PWD/##" -e 's/(passed|failed) in [0-9.]+s( \([0-9:]+\))?$/\1/' \
        -e 's/^(FAILED [^ ]+) - .*/\1/' -e '/^(FAILED|tests)/s#\\#/#g' -e "$NARROW"
    printf '\n'
}

step() { for number in "$@"; do ask questions.sql "Step $number"; done; }
broken() { for number in "$@"; do ask break.sql "Step $number"; done; }
answer() { for number in "$@"; do ask answers.sql "Question $number"; done; }
note() { printf '(%s)\n\n' "$1"; }
section() { printf '==== %s ====\n\n' "$1"; }
