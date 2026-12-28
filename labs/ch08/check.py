"""Mark the answers to section 8.10.

    python3 check.py              marks my_answers.py
    python3 check.py answers      marks the worked answers in answers.py

Each check is one line: a call, and what it should give. The data is chosen so that
a likely mistake gives a different result. Exits with 0 when every check passes.
"""

import importlib
import sys

DOLLAR = {"rate_date": "2025-01-15", "currency": "US DOLLAR", "central": "1548.20"}
POUND = {"rate_date": "2025-01-15", "currency": "POUNDS STERLING", "central": "1893.10"}
YUAN = {"rate_date": "2025-01-15", "currency": "YUAN/RENMINBI", "central": "211.35"}
DAY = [DOLLAR, POUND, YUAN]
FULL = {"US DOLLAR": 3, "POUNDS STERLING": 3, "EURO": 3, "YUAN/RENMINBI": 3}

# The function, what to give it, how to print that, the right result, and a hint.
CHECKS = [
    ("to_naira", (100, 1548.20), "100, 1548.20", 154820.0, "multiply the two"),
    ("is_large", (7500,), "7500", True, "at least 5,000"),
    ("is_large", (5000,), "5000", True, "at least 5,000 includes 5,000"),
    ("is_large", (4999,), "4999", False, "at least 5,000"),
    ("how_many_currencies", (DAY,), "one day's rows", 3, "a set keeps each name once"),
    ("how_many_currencies", (DAY + DAY,), "the same rows twice", 3, "a set keeps each name once"),
    ("dearest", (DAY,), "one day's rows", "POUNDS STERLING", "is the rate still text?"),
    ("tally", ("data/cbn_sample.csv",), '"data/cbn_sample.csv"', FULL, "count row by row"),
    ("tally", ("data/cbn_short.csv",), '"data/cbn_short.csv"', {**FULL, "EURO": 2}, "this file has two rows for the euro"),
]


def mark(function: object, given: tuple, right: object) -> str:
    """Call one function and say how it did."""
    try:
        result = function(*given)
    except Exception as error:  # whatever goes wrong in an answer, report it and go on
        return f"stopped with {type(error).__name__}: {error}"
    if result is None:
        return "not answered yet"
    if result == right and type(result) is type(right):
        return "PASS"
    return f"gave {result!r}"


def main() -> int:
    """Mark every answer, and return the exit code."""
    name = sys.argv[1] if len(sys.argv) > 1 else "my_answers"
    answers = importlib.import_module(name)
    passed = 0
    for function, given, shown, right, hint in CHECKS:
        verdict = mark(getattr(answers, function), given, right)
        print(f"{function}({shown}): {verdict}")
        if verdict == "PASS":
            passed = passed + 1
        elif verdict != "not answered yet":
            print(f"    expected {right!r}. Hint: {hint}.")
    print(f"\n{passed} of {len(CHECKS)} checks passed.")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
