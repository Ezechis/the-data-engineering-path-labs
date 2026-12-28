"""One server, and requests that come when they like. How long do they wait?

    python how_busy.py              from half busy to nearly full
    python how_busy.py 40 42        only these, in requests per second

One request needs 20 milliseconds of the server's time on average, so it can do 50 in a second.
--needs 10 makes the work half as long.
"""

import argparse
import math
import random

REQUESTS = 60_000


def percentile(waits: list[float], share: float) -> float:
    """Return the wait that this share of the requests does not exceed."""
    return sorted(waits)[math.ceil(share * len(waits)) - 1]


def one_server(per_second: float, needs_ms: float = 20, requests: int = REQUESTS,
               varies: bool = True) -> list[tuple[float, float]]:
    """Return when each request came and when it was done, in milliseconds."""
    chance = random.Random(26)
    now = free = 0.0
    done = []
    for _ in range(requests):
        now += chance.expovariate(per_second / 1000)
        # It begins when it has come and the one before it is done, whichever is later.
        free = max(now, free) + (chance.expovariate(1 / needs_ms) if varies else needs_ms)
        done.append((now, free))
    return done


def main(rates: list[float], needs_ms: float) -> None:
    """Print one line for each rate."""
    print("a second   busy   half wait up to   99 of 100 wait up to")
    for rate in rates:
        waits = [end - came for came, end in one_server(rate, needs_ms)]
        print(f"{rate:>8g}   {rate * needs_ms / 1000:>4.0%}   {percentile(waits, 0.5):>12,.0f} ms   {percentile(waits, 0.99):>18,.0f} ms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("rates", nargs="*", type=float, default=[25, 30, 35, 40, 45, 47.5, 49])
    parser.add_argument("--needs", type=float, default=20, help="milliseconds of work for one request")
    options = parser.parse_args()
    main(options.rates, options.needs)
