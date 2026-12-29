"""Begin the evening when the list is there, and not at a certain time.

    python when_it_comes.py 2027-01-28
"""

import sys
from datetime import date

import dagster as dg
import door
import town
from in_dagster import evening


@dg.sensor(job=evening, minimum_interval_seconds=300)
def the_list_is_there(context: dg.SensorEvaluationContext) -> dg.RunRequest | dg.SkipReason:
    """Go to the door. If today's list is complete, ask for one run, and give it a name."""
    day = f"{town.now():%Y-%m-%d}"
    if f"closing-{day}.csv.done" not in door.look():
        return dg.SkipReason("the list is not complete yet")
    return dg.RunRequest(run_key=f"evening of {day}", partition_key=day)


def main(day: str) -> None:
    """Look four times, as Dagster would do. It keeps a book of the names that it has begun."""
    begun: set[str] = set()
    for clock in ("18:45", "19:00", "19:15", "19:20"):
        town.set_to(town.on(date.fromisoformat(day), clock))
        answer = the_list_is_there(dg.build_sensor_context())
        if isinstance(answer, dg.SkipReason):
            print(f"{clock}  nothing begins: {answer.skip_message}")
        elif answer.run_key in begun:
            print(f"{clock}  nothing begins: “{answer.run_key}” was begun already")
        else:
            begun.add(answer.run_key)
            print(f"{clock}  begins “{answer.run_key}”")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
