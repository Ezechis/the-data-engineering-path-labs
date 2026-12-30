# The exchange's list

| | |
| --- | --- |
| **What comes** | One file for each trading day, with every order and every deal of the whole exchange: 265,000 lines and 17 MB a day, 4.1 GB a year |
| **What we keep** | Five lines a day: how many deals there were in each share, how many shares, and how much money |
| **How** | `python src/market.py take ~/exchange/2027-01-18.csv` |
| **What it tells us** | `python src/market.py ours`: which part of the market went through our hands |

## Why the list itself is not in `raw/`

Everything else in `raw/` is a file as it came. This is not. The exchange keeps its lists for seven years, and gives any of them to us again. So we keep what we have worked out, and not what we can fetch. If the exchange ever stops doing that, this has to be decided again.

If a corrected list comes, take it in like the first one. The new totals go beside the old ones, as copy 2, and the newest copy counts.

## What is put aside

A line without a proper quantity or a proper price is not counted. Its number is printed, and the line itself is kept in `raw/market_aside/`. Within a week somebody asks the exchange about it, and writes the answer into `docs/put-aside.csv`. `src/look.py` reminds us. Up to 10 such lines in a day are let pass. With more than that, nothing is kept, because then something is wrong with the list and not with a line.

## What was agreed

`contracts/exchange_list.json` has the columns that we need, when the list has to be there, whom to ring, and how it may change. `take` looks at the heading before it reads a line. If a column is missing, nothing is kept, and the message says whom we agreed it with. A new column hurts nobody.

## Our part

A deal has two sides: somebody buys, and somebody sells. If a client of ours stands on one side, we have half of that deal. So our part is what our clients have traded, divided by twice what was dealt.
