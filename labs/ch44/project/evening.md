# The evening, by itself

| | |
| --- | --- |
| **What has to happen** | `flow/evening.py`. Six steps, and each says what it needs |
| **Who begins it** | Dagster. It looks at the office's clock, and asks for every evening whose five o'clock has passed |
| **How to start it** | `bash flow/foreman.sh begin`, with the project's environment on. The page is `http://localhost:3000` |
| **Where it writes down what happened** | On that page, or `bash flow/foreman.sh diary` |
| **Why it has an environment of its own** | Dagster and dbt bring many libraries, and they need not agree. `requirements-dagster.txt` |

```
answers  ->  database  ->  looked  ->  kept
market   ----------------^        \->  our_part
```

## Not there yet

`market` waits for the exchange. A list is complete when there is a second file beside it, `2027-01-26.csv.done`. Until then it looks again every 15 minutes, 14 times. After that somebody has to phone the exchange.

## Stopped

Nothing that hangs on the step was begun. The old database is still there, and answers questions.

1. Read what the program said, on the page or in the diary. `docs/one-night.md` and `docs/market.md` say what can be the matter. If `looked` has stopped, no program is at fault, and `docs/looking.md` says what to do.
2. Put that right. Trying again without that is no use.
3. On the page, open the run and choose "Re-execute from failure". Every step may run twice.

## The computer was off

Begin it again, and wait. It asks for every evening that has no run yet, one after the other, the oldest first. The office can be asked only about *now*, so the last of these evenings brings everything that is new, and the others bring nothing from the office. The exchange's lists are taken day by day.

## Holidays

`flow/closed.csv`. When a holiday is announced, write it there, with the day on which you heard of it. Nobody's program has to be changed.

## In a firm

- The office's clock is the clock on the wall. Then a schedule can begin the evening: `dg.ScheduleDefinition(job=evening, cron_schedule="5 17 * * 1-5", execution_timezone="Africa/Lagos")`. But a schedule does not notice the evenings on which it was off. Our sensor does.
- `dagster dev` is for one person at a desk. On a server, its parts run as services, and they start when the computer does.
- When a step has stopped, or when nothing was begun, the evening is not made, and `src/watch.py` says so at half past seven. `docs/when-it-rings.md` says what to do then. The foreman cannot say it himself: if he is off, he says nothing.
