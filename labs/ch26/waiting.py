"""How many requests are at the server at one time? Count them, and then work it out."""

from bisect import bisect

from how_busy import one_server

LOOKS = 5_000  # how often somebody looks in and counts

if __name__ == "__main__":
    print("a second   counted   a second x how long they stay")
    for rate in (25, 40, 45):
        done = one_server(rate)
        came, left = [a for a, _ in done], [b for _, b in done]
        moments = [came[-1] * n / LOOKS for n in range(LOOKS)]
        counted = sum(bisect(came, at) - bisect(left, at) for at in moments) / LOOKS
        stay = sum(b - a for a, b in done) / len(done) / 1000
        # What really came in a second, because chance never gives exactly 40.
        print(f"{rate:>8}   {counted:>7.1f}   {len(done) / (came[-1] / 1000):>8.1f} x {stay:.3f} s = {len(done) / (came[-1] / 1000) * stay:.1f}")
