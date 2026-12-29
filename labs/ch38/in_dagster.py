"""The same plan, told to Dagster. The programs of the steps stay as they are.

    dagster dev -f in_dagster.py                then open http://localhost:3000
    python in_dagster.py 2027-01-25             one evening, without the page
"""

import subprocess
import sys
from datetime import date

import dagster as dg
import days
import town

EVENINGS = dg.StaticPartitionsDefinition([str(day) for day in days.working_days(date(2027, 1, 25), date(2027, 1, 29))])


def begin(context: dg.AssetExecutionContext, name: str) -> None:
    """Begin the program of a step, and tell Dagster how it ended."""
    program = [sys.executable, "steps.py", name, context.partition_key]
    done = subprocess.run(program, capture_output=True, encoding="utf-8")
    context.log.info(done.stdout.strip())
    if done.returncode in (3, 75):
        town.wait(15 if done.returncode == 3 else 5)            # in a firm: seconds_to_wait=900, or 300
        raise dg.RetryRequested(max_retries=13, seconds_to_wait=0)
    if done.returncode:
        raise dg.Failure(done.stdout.strip(), allow_retries=False)


@dg.asset(partitions_def=EVENINGS)
def prices(context: dg.AssetExecutionContext) -> None:
    begin(context, "prices")


@dg.asset(partitions_def=EVENINGS)
def holdings(context: dg.AssetExecutionContext) -> None:
    begin(context, "holdings")


@dg.asset(partitions_def=EVENINGS, deps=[prices])
def check(context: dg.AssetExecutionContext) -> None:
    begin(context, "check")


@dg.asset(partitions_def=EVENINGS, deps=[check, holdings])
def values(context: dg.AssetExecutionContext) -> None:
    begin(context, "values")


@dg.asset(partitions_def=EVENINGS, deps=[values])
def letters(context: dg.AssetExecutionContext) -> None:
    begin(context, "letters")


@dg.asset(partitions_def=EVENINGS, deps=[values])
def report(context: dg.AssetExecutionContext) -> None:
    begin(context, "report")


@dg.asset(partitions_def=EVENINGS, deps=[letters, report])
def close(context: dg.AssetExecutionContext) -> None:
    begin(context, "close")


STEPS = [prices, holdings, check, values, letters, report, close]
evening = dg.define_asset_job("evening", STEPS)
every_evening = dg.ScheduleDefinition(job=evening, cron_schedule="45 17 * * 1-5", execution_timezone="Africa/Lagos")
defs = dg.Definitions(assets=STEPS, jobs=[evening])
QUIET = {"loggers": {"console": {"config": {"log_level": "CRITICAL"}}}}
WORDS = {"STEP_SUCCESS": "done", "STEP_UP_FOR_RETRY": "once more", "STEP_FAILURE": "stopped", "STEP_SKIPPED": "not begun"}


def main(day: str) -> int:
    """Do one evening in this window, and show what Dagster has written into its diary."""
    result = dg.materialize(STEPS, partition_key=day, instance=dg.DagsterInstance.ephemeral(), run_config=QUIET, raise_on_error=False)
    for event in result.all_events:
        if event.event_type_value in WORDS:
            print(f"  {event.step_key:<12} {WORDS[event.event_type_value]}")
    return 0 if result.success else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
