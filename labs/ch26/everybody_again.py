"""A server stands still for five seconds. How long does it take until all is well again?

40 requests come in a second, and it can do 50. Nobody waits longer than two seconds. Who gives up
may ask again, and the server does not know that anybody has gone.
"""

from collections import deque

NEW, CAN_DO, PATIENCE = 40, 50, 2      # new ones a second, done in a second, seconds of patience
STOPS, STARTS = range(10, 15), (10, 14, 20, 30, 40, 60, 90)


def queue_lengths(tries: int, looks_first: bool = False) -> dict[int, int]:
    """Return how many requests are waiting at the end of some seconds.

    tries is how often each person asks. looks_first means that the server throws away, without any
    work, every request that has waited longer than anybody has patience.
    """
    waiting: deque[tuple[int, int]] = deque()   # when it came, and which try it is
    lengths = {}
    for second in range(max(STARTS) + 1):
        # Those who came three seconds ago and are still in the queue have given up, and ask again.
        gone = [(second, n + 1) for came, n in waiting if second - came == PATIENCE + 1 and n < tries]
        waiting.extend([(second, 1)] * NEW + gone)
        can_do = 0 if second in STOPS else CAN_DO
        while waiting and can_do:
            came, _ = waiting.popleft()
            if not (looks_first and second - came > PATIENCE):
                can_do -= 1
        if second in STARTS:
            lengths[second] = len(waiting)
    return lengths


if __name__ == "__main__":
    print("waiting after … seconds    " + "".join(f"{second:>7}" for second in STARTS))
    for words, case in {"nobody asks again": (1,), "everybody asks three times": (3,),
                        "the same, and it looks first": (3, True)}.items():
        print(f"{words:<29}" + "".join(f"{n:>7,}" for n in queue_lengths(*case).values()).removeprefix("  "))
