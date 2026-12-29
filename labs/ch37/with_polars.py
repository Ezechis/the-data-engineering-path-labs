"""How many deals came from each country? With Polars."""

import polars as pl

deals = pl.scan_csv("deals.csv")
answer = (deals.group_by("country").agg(pl.len().alias("count"), pl.col("quantity").sum().alias("sum"))
          .sort("count", descending=True).collect())
print(answer)
print(f"together: {answer['count'].sum():,} deals")
