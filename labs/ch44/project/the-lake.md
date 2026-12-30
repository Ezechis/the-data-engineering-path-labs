# The table that remembers

`work/` shows how our trades look *today*. If something is put right, the old number is gone. `lake/` keeps what they looked like on every evening, so that a month can be printed again exactly as somebody has seen it.

| | |
| --- | --- |
| **What is in it** | `trades`, one row for each trade: its number, day, branch, client number, company, side, quantity, sum and commission. And two short lists: `evenings` and `month_ends`, each with the number of a version |
| **What is never in it** | The name of a client, or anything else about a person. What is in here stays in here |
| **What it is made of** | `lake/register.ducklake` says what counts. `lake/files/` has the papers, as Parquet. Without the register nobody knows which of them count |
| **Who writes into it** | `src/lake.py`, and nobody else. No file is laid into `lake/files/` by hand, and none is taken away |
| **When** | Every evening, after it was looked at. The foreman does it, in the step `kept` |

## At the end of a month

When the page has gone to somebody outside the house, on the same day:

```
python src/lake.py close 2027-02
```

This gives the version a name, and a name is given once. If anybody asks later:

```
python src/lake.py month 2027-02
```

The page has both numbers, the one of that evening and today's, and each trade that was put right in between.

## How far back?

- Every month that was closed: for as long as the firm has to keep its books. Ask whoever is responsible for them. We do not know the number.
- Any other evening: the last 30 versions.

`python src/lake.py clean` does it, on the first Friday of a month. It compares every number before it throws anything away. **Send the second copy first.**

## Where it begins

The first evening in it is 16 February 2027. January was over by then. So the version with the name `2027-01` shows January as we knew it on 16 February, and not as it was on 29 January. Say so if you hand it to anybody.

## If it is lost

It cannot be made again from `raw/` with one command, as `work/` can. `python src/second_copy.py back` fetches it from the stick, with the sender's key.
