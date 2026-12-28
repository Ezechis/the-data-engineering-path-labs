"""Look up each fact that somebody took out of a report: are those words really on that page?"""

import csv
import re
from pathlib import Path


def pages_of(text):
    """Return {number of the page: its words, with one space between them}."""
    parts = re.split(r"^\[page (\d+)\]$", text, flags=re.MULTILINE)
    return {int(number): " ".join(words.split()) for number, words in zip(parts[1::2], parts[2::2])}


def verdict(pages, page, words):
    """Say what looking it up gave."""
    if page not in pages:
        return "THERE IS NO SUCH PAGE"
    return "found" if words in pages[page] else "NOT ON THAT PAGE"


if __name__ == "__main__":
    pages = pages_of(Path("data/annual_report.txt").read_text(encoding="utf-8"))
    with open("data/facts.csv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            said = verdict(pages, int(row["page"]), row["words"])
            print(f"{row['fact']:<26}{row['value']:>6} {row['unit']:<12} page {row['page']:<4}{said}")
