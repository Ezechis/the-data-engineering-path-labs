"""Look at your own plan. Nothing real is begun: a stand-in answers for each step.

    python yours.py mine/plan.toml

Emeka wants a page about the whole market every evening: python steps.py market. Put a step called market into the plan.
"""

import sys
from datetime import date
from pathlib import Path

import foreman


def go_through(plan: dict[str, dict], no_good: str = "") -> dict[str, str]:
    """Go through a plan as the foreman would. One step may be no good. Return how each step ended."""
    how: dict[str, str] = {}
    while True:
        ready = [name for name in plan if name not in how and all(how.get(other) == "done" for other in plan[name]["after"])]
        if not ready:
            return how
        how[ready[0]] = "stopped" if ready[0] == no_good else "done"


def look_at(place: Path) -> str | None:
    """Try the plan on four evenings. Return the first complaint."""
    try:
        plan = foreman.read_plan(place)
    except ValueError as problem:
        return f"nobody can work with this plan: {problem}"
    if "market" not in plan:
        return "there is no step called market"
    if "steps.py market" not in plan["market"].get("run", ""):
        return "the step market does not say what to run"
    if "market" in go_through(plan, no_good="check"):
        return "on Friday the list was no good, and the page about the market was made all the same"
    if "market" in go_through(plan, no_good="prices"):
        return "there was no list, and the page about the market was made all the same"
    if go_through(plan, no_good="market").get("letters") != "done":
        return "the page about the market did not work, and so five letters did not go"
    if go_through(plan, no_good="holdings").get("market") != "done":
        return "the office did not answer, and the page about the market waited for it. It needs only the prices"
    if go_through(plan, no_good="market").get("close") == "done":
        return "the page about the market was missing, and the evening was called complete"
    return None


def main() -> int:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print(__doc__, file=sys.stderr)
        return 2
    complaint = look_at(Path(sys.argv[1]))
    print(f"NOT YET: {complaint}" if complaint else "GOOD: the market has its page, and nobody's letter waits for it")
    return 1 if complaint else 0


if __name__ == "__main__":
    sys.exit(main())
