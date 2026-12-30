"""One evening's work, told to Dagster. It begins our programs, and does nothing of the work itself.

    bash flow/foreman.sh begin        then open http://localhost:3000

docs/evening.md says what to do when something has stopped.
"""

import csv
import os
import shutil
import subprocess
from datetime import date, datetime, time, timedelta
from pathlib import Path

import dagster as dg

FIRST, LAST = date(2027, 1, 25), date(2027, 12, 31)             # the first evening of this plan, and as far as we know the holidays
CLOSED = Path(__file__).with_name("closed.csv")
FIVE = time(17)
LISTS = Path.home() / "exchange"
PAUSE = int(os.environ.get("PAUSE", "900"))                     # seconds until we look for the list again
LOOKS = 14                                                      # three and a half hours
OFFICE_CLOCK = """
import duckdb, pathlib
office = duckdb.connect(pathlib.Path.home() / "office" / "office.duckdb", read_only=True)
print(office.execute("SELECT now FROM clock").fetchone()[0])"""


def working_days(first: date, last: date) -> list[str]:
    """Return every day from Monday to Friday that is no holiday."""
    with open(CLOSED, encoding="utf-8", newline="") as file:
        closed = {line["day"] for line in csv.DictReader(file)}
    every = (first + timedelta(days=many) for many in range((last - first).days + 1))
    return [str(day) for day in every if day.weekday() < 5 and str(day) not in closed]


EVENINGS = dg.StaticPartitionsDefinition(working_days(FIRST, LAST))


def run(*command: str) -> tuple[int, str]:
    """Run one of our programs. Return its exit code, and what it said."""
    # On Windows, "bash" alone can be another one than ours. which() takes the one that this window would take.
    program = shutil.which(command[0]) or command[0]
    done = subprocess.run([program, *command[1:]], capture_output=True, encoding="utf-8")
    return done.returncode, (done.stdout + done.stderr).strip()


def begin(context: dg.AssetExecutionContext, *command: str) -> None:
    """Begin one of our programs, and write down what it says. Any exit code but 0 stops what hangs on it."""
    code, words = run(*command)
    context.log.info(words or "it had nothing to say")
    if code:
        raise dg.Failure(f"exit code {code}: {(words.splitlines() or ['no reason given'])[-1]}", allow_retries=False)


@dg.asset(partitions_def=EVENINGS)
def answers(context: dg.AssetExecutionContext) -> None:
    """What the office says at five. On Fridays, everything that it has."""
    begin(context, "bash", "ask_office.sh")
    if date.fromisoformat(context.partition_key).weekday() == 4:
        begin(context, "python", "src/take_in.py", "everything")


@dg.asset(partitions_def=EVENINGS, deps=[answers])
def database(context: dg.AssetExecutionContext) -> None:
    """Our tables, with this evening in them. night.sh refuses what cannot be right."""
    begin(context, "bash", "night.sh", context.partition_key)


@dg.asset(partitions_def=EVENINGS)
def market(context: dg.AssetExecutionContext) -> None:
    """The exchange's list, added up. It waits until the exchange says that the list is complete."""
    place = LISTS / f"{context.partition_key}.csv"
    if not Path(f"{place}.done").exists():
        context.log.info(f"{place.name} is not complete yet")
        raise dg.RetryRequested(max_retries=LOOKS, seconds_to_wait=PAUSE)
    begin(context, "python", "src/market.py", "take", str(place))


@dg.asset(partitions_def=EVENINGS, deps=[database, market])
def looked(context: dg.AssetExecutionContext) -> None:
    """Can all of this be true? The questions are in checks/evening/, and this needs both."""
    begin(context, "python", "src/look.py", context.partition_key)


@dg.asset(partitions_def=EVENINGS, deps=[looked])
def kept(context: dg.AssetExecutionContext) -> None:
    """Only an evening that was looked at gets into the table that remembers. docs/the-lake.md says why."""
    begin(context, "python", "src/lake.py", "keep", context.partition_key)


@dg.asset(partitions_def=EVENINGS, deps=[looked])
def our_part(context: dg.AssetExecutionContext) -> None:
    """How much of the market was ours?"""
    begin(context, "python", "src/market.py", "ours")


STEPS = [answers, database, market, looked, kept, our_part]
# One step at a time: ask_office.sh and market.py both write into raw/arrived.csv.
evening = dg.define_asset_job("evening", STEPS, executor_def=dg.in_process_executor)


@dg.sensor(job=evening, minimum_interval_seconds=10, default_status=dg.DefaultSensorStatus.RUNNING)
def the_office_has_closed(context: dg.SensorEvaluationContext) -> list[dg.RunRequest] | dg.SkipReason:
    """Ask for every evening whose five o'clock has passed. Dagster begins no run_key a second time."""
    code, words = run("python", "-c", OFFICE_CLOCK)
    if code:
        return dg.SkipReason("nobody can read the office's clock just now")
    now = datetime.fromisoformat(words)
    past = [day for day in EVENINGS.get_partition_keys() if datetime.combine(date.fromisoformat(day), FIVE) <= now]
    return [dg.RunRequest(run_key=day, partition_key=day) for day in past] or dg.SkipReason("it is not five yet")


defs = dg.Definitions(assets=STEPS, jobs=[evening], sensors=[the_office_has_closed])
