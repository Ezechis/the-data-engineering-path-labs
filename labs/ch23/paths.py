"""List every place in a set of documents: how many have it, and what kinds of value are there."""

import json
import sys
from pathlib import Path


def places(value, path=""):
    """Yield (path, kind) for a value, and for everything inside it."""
    if isinstance(value, dict):
        for name, inside in value.items():
            yield from places(inside, f"{path}.{name}" if path else name)
    elif isinstance(value, list):
        if not value:
            yield path + "[]", "empty list"
        for inside in value:
            yield from places(inside, path + "[]")
    else:
        yield path, "null" if value is None else {str: "text", bool: "yes or no"}.get(type(value), "number")


def profile(documents):
    """Return {path: (how many documents have it, the kinds seen there)}."""
    found = {}
    for number, document in enumerate(documents):
        for path, kind in places(document):
            owners, kinds = found.setdefault(path, (set(), set()))
            owners.add(number)
            kinds.add(kind)
    return {path: (len(owners), sorted(kinds)) for path, (owners, kinds) in found.items()}


if __name__ == "__main__":
    documents = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    found = profile(documents)
    width = max(map(len, found)) + 3
    for path, (count, kinds) in found.items():
        print(f"{path:<{width}}{count} of {len(documents)}   {', '.join(kinds)}")
