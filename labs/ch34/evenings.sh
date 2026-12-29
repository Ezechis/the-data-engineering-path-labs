#!/usr/bin/env bash
# Play several evenings of January 2027, and ask the same questions on each of them, at five.
#     bash evenings.sh 6 8 new                        from the 6th to the 8th
#     bash evenings.sh 5 8 "new --back 120" numbers
set -euo pipefail
first=$1 last=$2
shift 2
for ((day = first; day <= last; day++)); do
    python office.py until "$(printf '2027-01-%02d 17:00' "$day")"
    for question in "$@"; do
        python take_in.py $question
    done
done
