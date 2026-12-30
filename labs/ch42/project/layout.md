# What we share, and how it is laid down

`python src/share.py` writes these files into `share/`. They are for the branch, and for anybody else who asks. They can be made again at any time, so they are not in Git.

| File | One row is | Order |
| --- | --- | --- |
| `rates.parquet` | one currency on one day, central rate | currency, then day |
| `prices.parquet` | one share on one day | share, then day |
| `inflation.parquet` | one basket in one month | basket, then month |
| `branch_months.parquet` | one branch in one month: trades, naira and commission | branch, then month |

Others rely on these files. `docs/who-reads.csv` says who, and `contracts/for_others.json` says on which columns. `share.py` writes nothing if one of them would be missing. If a column needs another name, put the new one beside the old one, tell the readers, and take the old one away when nobody reads it any more.

Nothing about a client is in `share/`, and nothing about a single trade. `wide_trades` is the table that people would like best, and it stays in the database: it has a name on every line.

**Decision, 26 December 2026: one file for all the rates, sorted by currency and day, in blocks of 8,192 rows.** Nearly everybody asks for one currency over a long time. Measured with `python src/share.py measure`:

                            files     bytes    the dollar since 2001     all rates of one day
    one file, by day            1   255,066         1 file, 266.2 kB         1 file, 270.9 kB
    one file, by currency       1   305,396         1 file, 313.3 kB         1 file, 321.2 kB
    the same, small blocks      1   183,234          1 file, 59.2 kB         1 file, 196.7 kB
    a folder for each year     26   251,148       26 files, 480.2 kB       26 files, 263.9 kB

**Look again** when the file is larger than 100 megabytes, or when most people ask for a day. Until then, folders only cost something.
