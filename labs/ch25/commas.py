"""Read one line of a CSV file twice: by cutting it at the commas, and by the rules of CSV."""

import csv

with open("data/accounts_2026-03-02.csv", encoding="utf-8", newline="") as file:
    line = file.readlines()[2]
print("the line: ", line.rstrip())
print("cut up:   ", line.rstrip().split(","))
print("read:     ", next(csv.reader([line])))
