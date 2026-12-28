"""Bring the same megabyte to the depot twice: as a thousand small things, and as one. Then fetch both."""

from visitor import Visitor

SMALL, HOW_MANY = 1_024, 1_000

if __name__ == "__main__":
    body = bytes(range(256)) * (SMALL * HOW_MANY // 256)
    print(f"{'':<16}{'to bring it':>14}{'to fetch it':>14}{'bytes fetched':>16}")
    for words, size in (("a thousand", SMALL), ("one", SMALL * HOW_MANY)):
        there, back = Visitor("test"), Visitor("test")
        place = f"size={size}/"
        for start in range(0, len(body), size):
            there.put(f"{place}{start // size:06d}", body[start:start + size])
        names = back.names(place)
        fetched = b"".join(back.get(name) for name in names)
        assert fetched == body
        print(f"{words:<16}{there.visits:>7,} visits{back.visits:>7,} visits{len(fetched):>16,}")
