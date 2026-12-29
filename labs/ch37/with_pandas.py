"""How many deals came from each country? With pandas."""

import pandas as pd

deals = pd.read_csv("deals.csv")
answer = deals.groupby("country")["quantity"].agg(["count", "sum"]).sort_values("count", ascending=False)
print(answer)
print(f"together: {answer['count'].sum():,} deals")
