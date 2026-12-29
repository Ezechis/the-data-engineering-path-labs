"""Which stretch of time does Dagster mean by a day? Ask it, with five days of a real April.

    python which_day.py
"""

import dagster as dg

WEEKDAYS = dg.TimeWindowPartitionsDefinition(start="2024-04-15", end="2024-04-23", cron_schedule="0 0 * * 1-5",
                                             fmt="%Y-%m-%d", timezone="Africa/Lagos")

if __name__ == "__main__":
    for key in WEEKDAYS.get_partition_keys():
        window = WEEKDAYS.time_window_for_partition_key(key)
        print(f"{key}   from {window.start:%a %d %B, %H:%M}   to {window.end:%a %d %B, %H:%M}")
