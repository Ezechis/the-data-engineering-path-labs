"""The changes that the brokerage's program had to save: 20,000 new balances of 2,000 clients.

    python3 changes.py            shows the first three

They are invented, and the same every time.
"""

import random

CLIENTS, CHANGES = 2_000, 20_000


def changes(many: int = CHANGES) -> list[tuple[str, str]]:
    """Return (client number, new balance), in the order in which they happened."""
    chance = random.Random(27)
    return [(f"{chance.randrange(1, CLIENTS + 1):07}", f"{chance.randrange(100, 500_000_000) / 100:.2f}")
            for _ in range(many)]


if __name__ == "__main__":
    for client_no, balance in changes(3):
        print(client_no, balance)
