"""The foreman. It goes through the plan of an evening, and writes everything into the diary.

    python foreman.py                               do whatever is still open, up to now
    python foreman.py 2027-01-25                    do that evening
    python foreman.py 2027-01-29 --again prices     do that step again, and all that hangs on it
    python foreman.py --plan                        what comes after what?

A step is a program. How it ended is in its exit code:

    0    done
    3    it is not there yet: look again in 15 minutes, until the time that the plan names
    75   busy: try again in 5 minutes, then in 10, 20 and 40
    any other    it is no good: stop here, and stop all that hangs on it
"""

import argparse
import csv
import shlex
import subprocess
import sys
import tomllib
from datetime import date, datetime, timedelta
from pathlib import Path

import days
import town

PLAN, DIARY = Path("plan.toml"), Path("diary.csv")
FIRST = date(2027, 1, 25)                                   # the first evening of this plan
STARTS = "17:45"
LOOK_AGAIN = 15                                             # minutes
PAUSES = (5, 10, 20, 40)                                    # minutes
SETTLED = ("done", "left out")                              # what comes after may begin
CLOSED = ("done", "left out", "stopped")                    # nobody touches it again without being told


def read_plan(place: Path = PLAN) -> dict[str, dict]:
    """Read the plan. Refuse one that can never be finished."""
    plan = {name: {"after": []} | step for name, step in tomllib.loads(place.read_text(encoding="utf-8")).items()}
    for name, step in plan.items():
        for other in step["after"]:
            if other not in plan:
                raise ValueError(f"{name} waits for {other}, and there is no such step")
    done: list[str] = []
    while len(done) < len(plan):
        ready = [name for name in plan if name not in done and set(plan[name]["after"]) <= set(done)]
        if not ready:
            raise ValueError(f"these steps wait for each other: {', '.join(name for name in plan if name not in done)}")
        done += ready
    return plan


def write_down(evening: date, step: str, what: str, words: str = "") -> None:
    """Put one line at the end of the diary, and show it."""
    new = not DIARY.exists()
    with open(DIARY, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        if new:
            writer.writerow(["moment", "evening", "step", "what", "words"])
        writer.writerow([f"{town.now():%Y-%m-%d %H:%M}", evening, step, what, words])
    if what != "begun":
        print(f"  {town.now():%H:%M}  {step:<12} {what:<9} {words}".rstrip(), flush=True)


def diary(evening: date | None = None) -> list[dict]:
    """Read the diary, or the lines of one evening."""
    if not DIARY.exists():
        return []
    with open(DIARY, encoding="utf-8", newline="") as file:
        return [line for line in csv.DictReader(file) if evening is None or line["evening"] == str(evening)]


def how_it_stands(evening: date) -> dict[str, str]:
    """Return the last thing that the diary says about each step of an evening."""
    return {line["step"]: line["what"] for line in diary(evening)}


def left_out(step: dict, evening: date) -> str:
    """Is this step not for this evening, or not any more? Say why."""
    if step.get("only_on", f"{evening:%A}") != f"{evening:%A}":
        return f"only on a {step['only_on']}"
    if "only_until" in step and town.now() > town.on(evening, step["only_until"]):
        return f"only until {step['only_until']} of its evening"
    return ""


def begin(step: dict, evening: date) -> tuple[int, str]:
    """Begin a step's program, wait for its end, and return its exit code and its last words."""
    program = [sys.executable if word == "python" else word for word in shlex.split(step["run"])]
    done = subprocess.run([*program, str(evening)], capture_output=True, encoding="utf-8")
    town.wait()                                             # if the light has gone, it has gone for the foreman too
    return done.returncode, ((done.stdout + done.stderr).strip().splitlines() or [""])[-1]


def do(name: str, step: dict, evening: date, tries: int) -> datetime | None:
    """Do one step, once. Return the time to come back to it, or nothing."""
    reason = left_out(step, evening)
    if reason:
        return write_down(evening, name, "left out", reason)
    write_down(evening, name, "begun")
    code, words = begin(step, evening)
    if code == 0:
        return write_down(evening, name, "done", words)
    if code == 3 and town.now() < town.on(evening, step.get("wait_until", STARTS)):
        write_down(evening, name, "later", words)
        return town.now() + timedelta(minutes=LOOK_AGAIN)
    if code == 75 and tries < len(PAUSES):
        write_down(evening, name, "busy", f"{words} (in {PAUSES[tries]} minutes)")
        return town.now() + timedelta(minutes=PAUSES[tries])
    return write_down(evening, name, "stopped", words)


def do_evening(plan: dict[str, dict], evening: date) -> bool:
    """Do what is open on one evening. Return whether all of it is settled."""
    for line in diary(evening):
        if line["what"] == "stopped" and how_it_stands(evening)[line["step"]] == "stopped":
            print(f"  {line['moment'][-5:]}  {line['step']:<12} stopped   {line['words']}")
    come_back: dict[str, datetime] = {}
    tries = dict.fromkeys(plan, 0)
    while True:
        stands = how_it_stands(evening)
        ready = [name for name in plan if stands.get(name) not in CLOSED
                 and all(stands.get(other) in SETTLED for other in plan[name]["after"])]
        if not ready:
            break
        name = min(ready, key=lambda name: come_back.get(name, town.now()))
        if name in come_back and come_back[name] > town.now():
            town.wait(round((come_back[name] - town.now()).total_seconds() / 60))
        again = do(name, plan[name], evening, tries[name])
        tries[name] += 1
        if again:
            come_back[name] = again
    for name in plan:
        if name not in stands:
            print(f"         {name:<12} not begun")
    return all(stands.get(name) in SETTLED for name in plan)


def open_evenings() -> list[date]:
    """Return every evening up to now on which something is still open."""
    known = {line["evening"] for line in diary()}
    finished = {day for day in known if how_it_stands(date.fromisoformat(day)).get("close") == "done"}
    refused = {day for day in known if "stopped" in how_it_stands(date.fromisoformat(day)).values()}
    until = town.now().date() if town.now() >= town.on(town.now().date(), STARTS) else town.now().date() - timedelta(days=1)
    return [day for day in days.working_days(FIRST, until) if str(day) not in finished | refused]


def again(plan: dict[str, dict], evening: date, name: str) -> None:
    """Write into the diary that a step has to be done again, and everything that hangs on it."""
    hangs = {name}
    for _ in plan:
        hangs |= {step for step in plan if hangs & set(plan[step]["after"])}
    for step in plan:
        if step in hangs and step in how_it_stands(evening):
            write_down(evening, step, "again")


def main(words: list[str] | None = None) -> int:
    """Go through the evenings. Return 0 if everything is settled."""
    parser = argparse.ArgumentParser(prog="foreman")
    parser.add_argument("evening", nargs="?", type=date.fromisoformat)
    parser.add_argument("--again", metavar="STEP")
    parser.add_argument("--plan", action="store_true")
    options = parser.parse_args(words)
    try:
        plan = read_plan()
    except ValueError as problem:
        print(f"REFUSED: {problem}")
        return 1
    if options.plan:
        for name, step in plan.items():
            print(f"{name:<12} after  {', '.join(step['after']) or '(nothing)'}")
        return 0
    good = True
    for evening in [options.evening] if options.evening else open_evenings():
        print(f"{evening:%A %d %B}")
        if options.again:
            again(plan, evening, options.again)
        good = do_evening(plan, evening) and good
    return 0 if good else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
