"""Two questions about our own sums. Does the company's invoice say the same? And would the alarm have rung for nothing?

    python prove.py
"""

import csv
from datetime import date, datetime, timedelta

from jump import read_hours, rings
from three_ways import read_month, read_prices


def our_days() -> dict[date, float]:
    """Return what each day of April has cost, by our own list. The free terabyte is used up first."""
    price, days = read_prices(), dict.fromkeys((date(2027, 4, 1) + timedelta(days=n) for n in range(30)), 0.0)
    free = price["free each month"]
    for question in read_month():
        read = max(question.gigabytes, price["least for a question"])
        paid = max(read - free, 0)
        free = max(free - read, 0)
        days[question.moment.date()] += paid / 1024 * price["a terabyte read"]
    return days


def main() -> None:
    """Hold the invoice against our days, and try the alarm out with other numbers."""
    ours = our_days()
    with open("in/invoice.csv", encoding="utf-8", newline="") as file:
        theirs = {date.fromisoformat(line["day"]): float(line["dollars"]) for line in csv.DictReader(file)}
    apart = {day: (dollars, ours[day]) for day, dollars in theirs.items() if abs(dollars - ours[day]) > 0.02}
    print(f"The invoice has {len(theirs)} days, and {len(theirs) - len(apart)} agree with our list to two cents.")
    print(f"  the invoice {sum(theirs.values()):.2f} dollars, our list {sum(ours.values()):.2f}")
    for day, (invoice, list_) in apart.items():
        print(f"  {day}: {invoice:.2f} and {list_:.2f}")
    print("\nHow often does the alarm ring, if an hour must cost so many times the dearest of the week?")
    print("  times   March   April   the strangers   the wall")
    march, april = read_hours("in/march.csv"), read_hours("in/april_hours.csv")
    for times in (1.5, 3, 5, 10, 15, 20, 120):
        calls = [rings(march, times), rings(april, times)]
        after = []
        for found, began in zip(calls, (datetime(2027, 3, 26, 12), datetime(2027, 4, 21, 14)), strict=True):
            hours = [int((hour.begins - began).total_seconds() // 3600) + 1 for hour, _ in found if hour.begins >= began]
            after.append(f"after {hours[0]} h" if hours else "never")
        print(f"  {times:>5}{len(calls[0]):>8}{len(calls[1]):>8}{after[0]:>16}{after[1]:>11}")


if __name__ == "__main__":
    main()
