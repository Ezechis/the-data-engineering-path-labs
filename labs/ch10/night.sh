# Fetch one day's rates at six o'clock. Do not copy it.
mkdir -p inbox
curl -s -o "inbox/$1.csv" "$RATES_URL/$1.csv"
