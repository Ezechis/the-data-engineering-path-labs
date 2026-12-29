#!/usr/bin/env bash
# Play the mornings of January 2027 with the job that is told its day: every morning at six, the day before.
#     bash mornings.sh 5 14
set -euo pipefail
for ((day = $1; day <= $2; day++)); do
    python office.py until "$(printf '2027-01-%02d 06:00' "$day")" > /dev/null
    python day.py "$(printf '2027-01-%02d' $((day - 1)))"
done
