"""A clock that begins programs. It plays some days of the town, and does what the real cron would do.

    python cron.py crontab.txt 2027-01-25 2027-01-29

Each minute, it reads the table from the top. If the five fields fit, it begins the command, and forgets about it.
A line with @reboot is begun when the computer comes on again.
"""

import shlex
import subprocess
import sys
from datetime import date, datetime, timedelta

import town


def fits(field: str, value: int) -> bool:
    """Does one field of a line fit? It is a star, a number, a list such as 1,3,5, or a span such as 1-5."""
    if field == "*":
        return True
    for part in field.split(","):
        first, _, last = part.partition("-")
        if int(first) <= value <= int(last or first):
            return True
    return False


def its_time(fields: list[str], moment: datetime) -> bool:
    """Do all five fields fit? cron counts the days of the week from Sunday, which is 0."""
    values = (moment.minute, moment.hour, moment.day, moment.month, moment.isoweekday() % 7)
    return all(fits(field, value) for field, value in zip(fields, values, strict=True))


def begin(command: str) -> None:
    """Begin a program, and do not look at how it ends."""
    print(f"  {town.now():%H:%M}  {command}")
    program = [sys.executable if word == "python" else word for word in shlex.split(command)]
    done = subprocess.run(program, capture_output=True, encoding="utf-8")
    for line in (done.stdout + done.stderr).splitlines():
        print(f"         {line}")


def play(table: list[str], first: date, last: date) -> None:
    """Go through the minutes of each evening."""
    lines = [line.strip().split(maxsplit=1 if line.startswith("@") else 5) for line in table if line.strip() and line[0] != "#"]
    for number in range((last - first).days + 1):
        day = first + timedelta(days=number)
        moment, dark = town.on(day, "17:00"), False
        print(f"{day:%A %d %B}")
        while moment < town.on(day, "23:00"):
            town.set_to(moment)
            if dark != town.happens("dark"):
                dark = not dark
                print(f"  {moment:%H:%M}  the light {'goes' if dark else 'comes back'}")
                for line in lines:
                    if not dark and line[0] == "@reboot":
                        begin(line[1])
            for line in lines:
                if not dark and line[0] != "@reboot" and its_time(line[:5], moment):
                    begin(line[5])
            moment = max(moment, town.now()) + timedelta(minutes=1)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    with open(sys.argv[1], encoding="utf-8") as file:
        play(file.readlines(), date.fromisoformat(sys.argv[2]), date.fromisoformat(sys.argv[3]))
