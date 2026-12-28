"""Hold the rule of section 26.6 against two kinds of work. The rule: the work, divided by the part that is free."""

from how_busy import one_server

NEEDS_MS = 20
REQUESTS = 300_000


def average(per_second: float, varies: bool) -> float:
    """Return how long a request takes on average, in milliseconds."""
    done = one_server(per_second, NEEDS_MS, REQUESTS, varies)
    return sum(end - came for came, end in done) / len(done)


print("busy   the rule says   the work varies   always 20 ms")
for per_second in [25, 40, 45]:
    busy = per_second * NEEDS_MS / 1000
    print(f"{busy:>4.0%}   {NEEDS_MS / (1 - busy):>10.0f} ms   {average(per_second, True):>12.0f} ms   {average(per_second, False):>9.0f} ms")
