"""Five changes come to the gate, one after the other. Which of them get in?

    python at_the_gate.py

Each is made in a fresh clone of shared.git, as if by somebody who has never been here before.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SHARED = Path("shared.git").resolve()
CHANGES = [
    ("January's rate is written over", "data/rates.csv", "2026-01-01,a branch,1.00", "2026-01-01,a branch,0.90"),
    ("a name that nobody uses", "src/month.py", "    totals: dict", "    today = date.today()\n    totals: dict"),
    ("a price with a small error in it", "src/month.py", 'Decimal(line["price_ngn"])', 'float(line["price_ngn"])'),
    ("a file that stayed at home", "src/commission.py", 'Path("data/rates.csv")', 'Path("data/rates_2027.csv")'),
    ("a new agreement, from March on", "data/rates.csv", "2026-01-01,0020981,0.25\n", "2026-01-01,0020981,0.25\n2027-03-01,0031544,0.80\n"),
]


def git(folder: Path, *words: str) -> subprocess.CompletedProcess:
    """Run git in a folder, and keep what it says."""
    return subprocess.run(["git", "-C", str(folder), *words], capture_output=True, encoding="utf-8")


def push(words: str, file: str, old: str, new: str) -> tuple[bool, list[str]]:
    """Clone, change, commit and push. Return whether it got in, and what the gate said."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        clone = Path(folder) / "clone"
        git(Path(folder), "-c", "core.autocrlf=false", "clone", "-q", str(SHARED), str(clone))
        for name, value in (("user.name", "Somebody"), ("user.email", "somebody@example.com"), ("core.autocrlf", "false")):
            git(clone, "config", name, value)
        text = (clone / file).read_text(encoding="utf-8")
        if old not in text:
            raise SystemExit(f"{file} is not as section 39.5 left it. Begin again: bash begin.sh")
        (clone / file).write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
        git(clone, "commit", "-q", "-a", "-m", words)
        answer = git(clone, "push", "-q", "origin", "main")
        return answer.returncode == 0, [line.removeprefix("remote:").strip() for line in answer.stderr.splitlines()]


def main() -> None:
    """Send the five changes, and print a line for each."""
    for words, *change in CHANGES:
        is_in, said = push(words, *change)
        why = "" if is_in else next((line.split("  ")[-1].strip() for line in said if line.startswith("NO")), "there is no gate")
        print(f"{'let in' if is_in else 'refused':<8} {words:<34} {why}".rstrip(), flush=True)


if __name__ == "__main__":
    main()
