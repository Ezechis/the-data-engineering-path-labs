"""A program with a mistake in it, for section 8.8."""


def central_rate(row: dict[str, str]) -> float:
    """Return the central rate in a row, as a number."""
    return float(row["centre"])


row = {"rate_date": "2025-01-15", "currency": "US DOLLAR", "central": "1548.20"}
print("Reading the row for", row["currency"])
print(central_rate(row))
