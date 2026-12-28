"""Make a sheet out of documents, as many tools do: one line for each director and each dividend."""

import json
from decimal import Decimal
from itertools import product
from pathlib import Path

companies = json.loads(Path("data/disclosures.json").read_text(encoding="utf-8"))

sheet = []
for company in companies:
    for director, dividend in product(company.get("directors", []), company.get("dividends", [])):
        sheet.append({"symbol": company["symbol"], "director": director["name"],
                      "year": dividend["year"], "per_share": Decimal(str(dividend["per_share"]))})

print(f"{len(companies)} documents became {len(sheet)} lines")
for symbol in sorted({line["symbol"] for line in sheet}):
    total = sum(line["per_share"] for line in sheet if line["symbol"] == symbol)
    print(f"{symbol:<11}{total:>8}")
