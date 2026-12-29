"""Write the deals into a file of their own. It opens the file, and trusts that all goes well."""

import csv

from belt import rows

out = open("deals.csv", "w", encoding="utf-8", newline="")
writer = csv.writer(out)
writer.writerow(["day", "symbol", "quantity", "price_ngn", "country"])
for line in rows("orders.csv"):
    if line["what"] == "deal":
        writer.writerow([line["moment"][:10], line["symbol"], int(line["quantity"]), line["price_ngn"], line["country"]])
out.close()
