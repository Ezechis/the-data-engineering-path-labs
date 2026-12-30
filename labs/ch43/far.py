"""How long does a question take, if the computer stands somewhere else?

    python far.py [QUESTIONS]        2,000, if nothing is said

Light needs a second for 200,000 kilometres in a glass cable. No cable is straight, and there are machines on the way.
So these are the shortest times that there can ever be, and the true ones are longer.
"""

import sys
from math import acos, cos, radians, sin

LAGOS = (6.45, 3.40)
PLACES = {"in the next room": LAGOS, "Cape Town": (-33.92, 18.42), "Johannesburg": (-26.20, 28.05), "London": (51.51, -0.13), "Oregon": (45.84, -119.70)}
KILOMETRES_A_SECOND = 200_000


def distance(one: tuple[float, float], other: tuple[float, float]) -> float:
    """Return the kilometres between two places, over the round earth."""
    (a, b), (c, d) = (tuple(map(radians, place)) for place in (one, other))
    return 6371 * acos(min(1.0, sin(a) * sin(c) + cos(a) * cos(c) * cos(b - d)))


def main(words: list[str]) -> int:
    """Print the table."""
    many = int(words[0]) if words else 2000
    print(f"{'':18}{'km':>8}{'there and back':>17}{f'{many:,} questions':>18}{'one large one':>16}")
    for name, place in PLACES.items():
        far = distance(LAGOS, place)
        trip = 2 * far / KILOMETRES_A_SECOND
        print(f"{name:18}{far:8,.0f}{trip * 1000:14.0f} ms{trip * many:16,.0f} s{trip:14.2f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
