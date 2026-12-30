"""Lay the evening of 5 January down, and die before the line is written."""

import os

from lake import TYPES, open_lake

con = open_lake()
con.execute("BEGIN")
con.execute(f"INSERT INTO trades FROM read_csv('in/trades/2027-01-05.csv', {TYPES})")
print("the paper lies in files/. Now somebody pulls the plug", flush=True)
os._exit(1)
