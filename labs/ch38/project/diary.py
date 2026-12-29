"""What has the foreman written down? The newest run of each evening, and how each step of it ended.

    bash flow/foreman.sh diary
"""

import sys

import dagster as dg

WORDS = {"STEP_SUCCESS": "done", "STEP_UP_FOR_RETRY": "later", "STEP_FAILURE": "stopped", "STEP_SKIPPED": "not begun"}


def lines(instance: dg.DagsterInstance, run_id: str) -> list[tuple[str, str, str]]:
    """Return step, how it ended, and the last words of its program."""
    said: dict[str, str] = {}
    ended: dict[str, str] = {}
    for entry in instance.all_logs(run_id):
        if entry.step_key and not entry.is_dagster_event:
            said[entry.step_key] = entry.user_message.splitlines()[-1]
        elif entry.is_dagster_event and entry.get_dagster_event().event_type_value in WORDS:
            ended[entry.step_key] = WORDS[entry.get_dagster_event().event_type_value]
    return [(step, how, said.get(step, "")) for step, how in ended.items()]


def main() -> None:
    """Print the diary, the oldest evening first."""
    with dg.DagsterInstance.get() as instance:
        newest = {}
        for run in instance.get_runs():                                 # they come with the newest first
            newest.setdefault(run.tags.get("dagster/partition", "?"), run)
        for evening, run in sorted(newest.items()):
            print(f"{evening}  {run.status.value.lower()}")
            for step, how, words in lines(instance, run.run_id):
                print(f"  {step:<9} {how:<9} {words}".rstrip())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
