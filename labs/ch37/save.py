"""Write the deals into saved.csv, and say now and then how far we are. There is no error, and there is no file."""

from collections.abc import Iterable, Iterator

from belt import Event, checked, only_deals, rows
from doors import whole_file


def save(deals: Iterable[Event], path: str) -> Iterator[int]:
    """Write the deals, and hand out the number of each thousandth one."""
    with whole_file(path) as file:
        for number, deal in enumerate(deals, start=1):
            file.write(f"{deal.day},{deal.symbol},{deal.quantity},{deal.price_ngn}\n")
            if number % 1000 == 0:
                yield number


save(only_deals(checked(rows("orders.csv"), [])), "saved.csv")
print("saved")
