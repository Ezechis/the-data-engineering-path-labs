"""Keep a second copy of raw/ and of the project's history in a depot, and bring it back from there.

    python src/second_copy.py send      bring what is not there yet
    python src/second_copy.py check     fetch everything, and hold it against the register
    python src/second_copy.py back      fetch every file that raw/ should have here, and has not

The history goes along as one file, a bundle, because the programs are lost with the computer too.
What Git leaves out (.env, work/, share/) is not in the copy. Passwords are made new, and the rest is made again.
"""

import subprocess
import sys
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import land
import safely
from visitor import Visitor

BUCKET = "naija-second-copy"


def git(*words: str) -> bytes:
    return subprocess.run(["git", *words], check=True, capture_output=True).stdout


def name_of_history() -> str:
    """Name the history after its last commit. The time comes first, so the newest is the last in a list."""
    seconds, commit = git("show", "-s", "--abbrev=12", "--format=%ct %h", "HEAD").decode().split()
    return f"history/{datetime.fromtimestamp(int(seconds), timezone.utc):%Y-%m-%dT%H%M%S}-{commit}.bundle"


def send(depot: Visitor) -> tuple[int, bool]:
    """Bring what is new. Return how many files that were, and whether the history was new as well."""
    if faults := land.faults():
        raise ValueError(f"raw/ is not as it came, so nothing is copied: {faults[0]}")
    there = set(depot.names())
    new = [line["file"] for line in land.register() if line["file"] not in there]
    for name in new:
        depot.put(name, Path(name).read_bytes(), only_if_free=True)
    history = name_of_history()
    if history not in there:
        depot.put(history, git("bundle", "create", "-q", "-", "--all"), only_if_free=True)
    return len(new), history not in there


def fetch(depot: Visitor, line: dict) -> bytes:
    """Return one file from the depot, if it is still the one that came."""
    body = depot.get(line["file"])
    if sha256(body).hexdigest() != line["sha256"]:
        raise ValueError(f"the copy is not what came: {line['file']}")
    return body


def back(depot: Visitor) -> int:
    """Put every file of the register that is missing here back into its place."""
    missing = [line for line in land.register() if not Path(line["file"]).exists()]
    for line in missing:
        place = Path(line["file"])
        place.parent.mkdir(parents=True, exist_ok=True)
        safely.write(place, fetch(depot, line))
        place.chmod(0o444)
    return len(missing)


if __name__ == "__main__":
    asked, depot = sys.argv[1], Visitor(BUCKET)
    if asked == "send":
        files, history = send(depot)
        print(f"{files} new files, and {'a new' if history else 'no new'} history")
    elif asked == "check":
        sizes = [len(fetch(depot, line)) for line in land.register()]
        print(f"{len(sizes)} files fetched, {sum(sizes):,} bytes, all as they came")
    elif asked == "back":
        print(f"{back(depot)} files are back in raw/")
