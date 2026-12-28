"""Store small numbers in as few bits as possible.

    python3 bits.py 4127 5000
"""

import sys

TOGETHER = 80


def width(largest: int) -> int:
    """Return how many bits are needed for numbers up to this one."""
    return max(1, largest.bit_length())


def pack(numbers: list[int]) -> tuple[bytes, int, int]:
    """Return the packed bytes, the bits for each number, and how many numbers there are."""
    each, packed = width(max(numbers)), bytearray()
    for begin in range(0, len(numbers), TOGETHER):
        long = 0
        for number in reversed(numbers[begin:begin + TOGETHER]):
            long = long << each | number
        packed += long.to_bytes(TOGETHER * each // 8, "little")
    return bytes(packed), each, len(numbers)


def unpack(packed: bytes, each: int, many: int) -> list[int]:
    """Return the numbers again."""
    numbers, size, only_one = [], TOGETHER * each // 8, (1 << each) - 1
    for begin in range(0, len(packed), size):
        long = int.from_bytes(packed[begin:begin + size], "little")
        numbers += [long >> place * each & only_one for place in range(TOGETHER)]
    return numbers[:many]


if __name__ == "__main__":
    most = width(5_000)
    for word in sys.argv[1:]:
        print(f"{int(word):>5,} is {int(word):0{most}b}")
    print(f"{most} bits are enough up to {(1 << most) - 1:,}, and {most - 1} bits up to {(1 << most - 1) - 1:,}")
    packed, each, _ = pack([4_127] * 200_000)
    print(f"200,000 quantities: {200_000 * 4:,} bytes with 32 bits for each, {len(packed):,} with {each}")
