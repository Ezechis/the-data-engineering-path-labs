"""Read the same bytes with four code books."""

from pathlib import Path

received = Path("data/partners_old.csv").read_bytes()
for book in ["utf-8", "cp1252", "mac_roman", "cp437"]:
    try:
        second_line = received.decode(book).splitlines()[1]
    except UnicodeDecodeError as problem:
        print(f"{book:<10} stops at byte {problem.start}, which is {received[problem.start]:x}")
    else:
        print(f"{book:<10} {second_line}")
