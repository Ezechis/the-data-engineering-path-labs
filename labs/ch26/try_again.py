"""Ask 100,000 times, and try each request up to three times. When does that help?"""

import random

REQUESTS, TRIES = 100_000, 3


def lost_alone(chance: random.Random, share: float) -> int:
    """Each try may fail by itself. A request is lost if all its tries fail."""
    return sum(all(chance.random() < share for _ in range(TRIES)) for _ in range(REQUESTS))


def lost_together(chance: random.Random, share: float) -> int:
    """The thing that every try needs is away for a share of the time. Then all tries fail together."""
    return sum(chance.random() < share for _ in range(REQUESTS))


if __name__ == "__main__":
    dice = random.Random(26)
    print(f"2 in 100 tries fail, each by itself:       {lost_alone(dice, 0.02):>5,} requests lost")
    print(f"2 minutes in 100, the power is away:       {lost_together(dice, 0.02):>5,} requests lost")
