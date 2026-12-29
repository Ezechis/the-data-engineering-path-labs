"""Would the tests notice? Make one small mistake at a time, in a copy, and see whether any test says so.

    python try_to_break.py ada
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RATE, MONTH, RATES = "src/commission.py", "src/month.py", "data/rates.csv"
MISTAKES = [
    (RATE, '"1.00"', '"0.90"', "the usual rate is another one"),
    (RATE, '"0.25"', '"0.52"', "two digits of the agreement have changed places"),
    (RATES, "a branch,1.00", "a branch,0.90", "the usual rate is another one"),
    (RATES, "0020981,0.25", "0020981,0.52", "two digits of the agreement have changed places"),
    (RATE, "/ 100)", "/ 10)", "ten times the commission"),
    (RATE, "USUAL if trade.branch else IN_THE_APP", "USUAL", "the app is forgotten"),
    (RATE, '"a branch" if trade.branch else "the app"', '"a branch"', "the app is forgotten"),
    (RATE, "first <= day", "first < day", "a rate begins one day late"),
    (RATE, "begun[-1]", "begun[0]", "the oldest rate counts for ever"),
    (MONTH, "== month", "!= month", "every month but this one"),
    (MONTH, 'trade.branch or "The app"', "trade.branch", "the app has no name"),
]


def can_be_made(project: Path, file: str, old: str) -> bool:
    """Is there such a place in this version of the project?"""
    return (project / file).is_file() and old in (project / file).read_text(encoding="utf-8")


def noticed(project: Path, file: str, old: str, new: str) -> bool:
    """Make one mistake in a copy, and run the tests there."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(shutil.copytree(project, Path(folder) / "copy", ignore=shutil.ignore_patterns(".git", "__pycache__")))
        text = (copy / file).read_text(encoding="utf-8")
        (copy / file).write_text(text.replace(old, new, 1), encoding="utf-8")
        tests = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], cwd=copy, capture_output=True)
        return tests.returncode == 1                    # 1: a test has said no. Anything else is another trouble


def main(project: Path) -> int:
    """Try every mistake that can be made here. Return 1 if one of them got through."""
    through = tried = 0
    for file, old, new, words in MISTAKES:
        if can_be_made(project, file, old):
            found = noticed(project, file, old, new)
            tried, through = tried + 1, through + (not found)
            print(f"{'noticed' if found else 'NOBODY NOTICED':<16} {words}", flush=True)
    print(f"{through} of {tried} mistakes got through")
    return 1 if through else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1])))
