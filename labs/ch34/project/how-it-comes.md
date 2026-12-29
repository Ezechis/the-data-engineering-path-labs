# How it comes, and what we cannot see

One line for each source. If a source is added, its line is added here on the same day.

| Source | How it comes | What we ask for | What we would not notice | When we look at all of it |
| --- | --- | --- | --- | --- |
| Trades | We ask the office's system, every evening at five | Whatever has a later stamp than our newest one, and two hours more. Then the number of every trade | A row that was changed without a new stamp | Every Friday: everything |
| Rates | We fetch the bank's list | All of it, about 8 MB | Nothing, because we get everything | Each time |
| Inflation | We fetch the bank's list | All of it | Nothing | Each time |
| Clients | The front desk brings a list, four times a year | All of it | What is true between two lists. The slips tell us | Each time |
| Slips | The front desk brings them | All of them | A slip that nobody has written | Each time |
| Everything else | The back office brings a list | All of it | What happens after the list | Each time |

## Why two hours

A form in the office's system gets its stamp when it is **opened**. It is saved later, and after 60 minutes the system throws it away. So nothing can be more than 60 minutes behind its stamp. We look back 120 minutes, because it costs only a few rows an evening.

**Ask the back office again** if they change that rule. Our program cannot find out.

## When an answer is no good

It stays in `raw/`, because it did arrive. Write its name and the reason into `docs/set-aside.txt`, one line for each, and `src/play.py` passes it over. Then ask the office again.

## What happened before

Until 24 December 2026 the trades came as a list, and the branches as another one. Both are still in `raw/trades` and `raw/trade_branch`, and no program reads them any more. On 4 January 2027 the office's first answer had the same 300 trades in it.
