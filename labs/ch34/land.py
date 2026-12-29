"""Keep what arrives, exactly as it came, and see later that nobody has touched it.

    python land.py keep SOURCE DAY FILE [--arrived DAY]    put a copy into raw/
    python land.py newest SOURCE [--each-day]              say where the newest copy is
    python land.py check                                   is everything still as it came?
    python land.py compare FOLDER                          is each file of that folder in raw/?

The first copy is raw/SOURCE/DAY/1/FILE. If another one comes for the same day, it goes into 2, and
so on. Nothing is ever replaced. raw/arrived.csv has a line for each copy, with its fingerprint.
"""

import argparse
import csv
import io
import re
import sys
from datetime import date
from hashlib import sha256
from pathlib import Path

import safely

RAW = Path("raw")
REGISTER = RAW / "arrived.csv"
DAY_IN_A_NAME = re.compile(r"\d{4}-\d{2}-\d{2}")
HEADINGS = ["source", "day", "copy", "arrived", "bytes", "sha256", "file"]


def register() -> list[dict]:
    """Return every line of the register, the oldest first."""
    if not REGISTER.exists():
        return []
    with open(REGISTER, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def as_csv(lines: list[dict]) -> bytes:
    """Return the register as it stands in its file."""
    text = io.StringIO()
    writer = csv.DictWriter(text, HEADINGS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(lines)
    return text.getvalue().encode()


def keep(body: bytes, source: str, day: date, name: str, arrived: date | None = None) -> tuple[str, bool]:
    """Keep one file. Return where it is, and whether it is a new one."""
    fingerprint = sha256(body).hexdigest()
    lines = register()
    before = [line for line in lines if (line["source"], line["day"]) == (source, day.isoformat())]
    if before and before[-1]["sha256"] == fingerprint:
        return before[-1]["file"], False
    copy = len(before) + 1
    target = RAW / source / day.isoformat() / str(copy) / name
    target.parent.mkdir(parents=True, exist_ok=True)
    # The file first, and then its line. If the light goes between them, nobody has been told anything yet.
    safely.write(target, body)
    target.chmod(0o444)  # everybody may read it, and nobody may write in it
    new = [source, day, copy, arrived or date.today(), len(body), fingerprint, target.as_posix()]
    safely.write(REGISTER, as_csv([*lines, dict(zip(HEADINGS, new))]))
    return target.as_posix(), True


def newest(source: str) -> dict[str, str]:
    """Return the newest copy for each day of a source, the last day at the end."""
    lines = [line for line in register() if line["source"] == source]
    return {line["day"]: line["file"] for line in sorted(lines, key=lambda line: (line["day"], int(line["copy"])))}


def faults() -> list[str]:
    """Return what is no longer as it came, one sentence for each file."""
    lines = {line["file"]: line["sha256"] for line in register()}
    here = {path.as_posix(): path for path in RAW.rglob("*") if path.is_file() and path != REGISTER}
    changed = [name for name in lines if name in here and sha256(here[name].read_bytes()).hexdigest() != lines[name]]
    return [*(f"CHANGED: {name}" for name in changed),
            *(f"GONE: {name}" for name in lines if name not in here),
            *(f"NOBODY HAS REGISTERED: {name}" for name in sorted(here) if name not in lines)]


def without_a_copy(folder: Path) -> tuple[int, list[str]]:
    """Count the files of a folder, and name each one that is not in raw/ with its name, its day and its contents."""
    kept = {(Path(line["file"]).name, line["day"], sha256(Path(line["file"]).read_bytes()).hexdigest())
            for line in register() if Path(line["file"]).exists()}
    files = sorted(path for path in folder.rglob("*") if path.is_file())

    def is_kept(path: Path) -> bool:
        contents, day = sha256(path.read_bytes()).hexdigest(), DAY_IN_A_NAME.search(path.name)
        return any((name, body) == (path.name, contents) and (day is None or day[0] == kept_for)
                   for name, kept_for, body in kept)
    return len(files), [path.as_posix() for path in files if not is_kept(path)]


def main(words: list[str] | None = None) -> int:
    """Do what was asked, and return the exit code."""
    parser = argparse.ArgumentParser(prog="land")
    asked = parser.add_subparsers(dest="asked", required=True)
    one = asked.add_parser("keep")
    one.add_argument("source")
    one.add_argument("day", type=date.fromisoformat, help="the day that the file is about")
    one.add_argument("file", type=Path)
    one.add_argument("--arrived", type=date.fromisoformat, help="the day it reached you, if that was not today")
    two = asked.add_parser("newest")
    two.add_argument("source")
    two.add_argument("--each-day", action="store_true", help="the newest copy of every day")
    asked.add_parser("check")
    three = asked.add_parser("compare")
    three.add_argument("folder", type=Path)
    options = parser.parse_args(words)

    if options.asked == "keep":
        place, is_new = keep(options.file.read_bytes(), options.source, options.day, options.file.name, options.arrived)
        print("kept" if is_new else "the same as", place)
        return 0
    if options.asked == "newest":
        found = list(newest(options.source).values())
        if not found:
            print(f"ERROR: nothing has arrived from {options.source}", file=sys.stderr)
            return 1
        # A shell on Windows would take the usual end of a line there for a part of the name.
        sys.stdout.buffer.write("\n".join(found if options.each_day else found[-1:]).encode() + b"\n")
        return 0
    if options.asked == "compare":
        many, alone = without_a_copy(options.folder)
        print("\n".join(f"NOT IN raw/: {name}" for name in alone)
              or f"{many} files in {options.folder}, and each is in raw/ with the same name and the same contents")
        return 1 if alone or not many else 0
    found = faults()
    print("\n".join(found) or f"{len(register())} files, all as they came")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
