"""Where is a line when the program has "written" it?"""

import os
from pathlib import Path

PATH = Path("work/stations.txt")

if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    with open(PATH, "w", encoding="utf-8", newline="") as file:
        file.write("0004127\t150000.00\n")
        print("after write:", PATH.stat().st_size, "bytes in the file")
        file.flush()
        print("after flush:", PATH.stat().st_size, "bytes in the file")
        os.fsync(file.fileno())
        print("after fsync:", PATH.stat().st_size, "bytes in the file")
