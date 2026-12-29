"""Look at your own tests. A good test lets the right program through, and stops every wrong one.

    python yours.py mine/test_settled.py

It puts your tests beside settled.py, and then beside six programs that are like it, each with one mistake.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MISTAKES = [
    ("day.weekday() < 5", "day.weekday() < 6", "Saturday counts as a working day"),
    ("1 if day >= NEW_RULE else 2", "1", "the old rule is forgotten, and May 2026 is wrong now"),
    ("day >= NEW_RULE", "day > NEW_RULE", "the new rule begins one day late"),
    ("day.weekday() < 5", "day.weekday() < 4", "Friday does not count as a working day"),
    (" and day not in holidays", "", "nobody has asked for the holidays"),
    ("day.weekday() < 5 and day not in holidays", "day.weekday() < 5 or day not in holidays", "one of the two is enough: no weekend, or no holiday"),
]


def tests_say(tests: Path, text: str) -> int:
    """Run the reader's tests beside one program. Return pytest's exit code."""
    with tempfile.TemporaryDirectory() as folder:
        shutil.copy(tests, Path(folder) / "test_yours.py")
        (Path(folder) / "settled.py").write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "test_yours.py"],
                              cwd=folder, capture_output=True).returncode


def look_at(tests: Path) -> str | None:
    """Return the first complaint."""
    good = (HERE / "settled.py").read_text(encoding="utf-8")
    answer = tests_say(tests, good)
    if answer == 5:
        return "there is no test in this file. The name of a test begins with test_"
    if answer:
        return "your tests stop a program that is right. Work the day out once more, with a calendar"
    for old, new, words in MISTAKES:
        assert good.count(old) == 1, old
        if tests_say(tests, good.replace(old, new)) == 0:
            return f"this mistake got through: {words}"
    return None


def main() -> int:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print(__doc__, file=sys.stderr)
        return 2
    complaint = look_at(Path(sys.argv[1]))
    print(f"NOT YET: {complaint}" if complaint else f"GOOD: the right program passes, and {len(MISTAKES)} wrong ones do not")
    return 1 if complaint else 0


if __name__ == "__main__":
    sys.exit(main())
