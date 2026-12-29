"""Two questions to the same chain. Something is wrong with the second answer."""

from belt import checked, only_deals, rows

deals = only_deals(checked(rows("sample.csv"), []))
print("deals: ", sum(1 for _ in deals))
print("shares:", sum(deal.quantity for deal in deals))
