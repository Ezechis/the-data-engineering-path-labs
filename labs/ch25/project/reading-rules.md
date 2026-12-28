# How we read what we are sent

One line for each source. What each file looks like is in `agreements/`. If a rule is not here, ask the sender, and write the answer down with the day.
Whatever does not fit is refused, with the reason. Nobody guesses.

| Source | Code book | Amounts | No value | Days and moments |
| --- | --- | --- | --- | --- |
| `cbn_history`, Central Bank | UTF-8 | A point, four decimals | A currency that is not there | `ratedate`, year first |
| `cbn_inflation`, Central Bank | UTF-8 | A point, two decimals, as text. Below zero is allowed | Not seen yet | `tyear` and `tmonth`. We store the first of the month |
| `price_lists`, invented | UTF-8 | A point before the kobo, commas between thousands, brackets below zero. **Value is in thousands of naira** | A dash: the share was not traded. No price, and 0 shares | Day first in the title. The name of the file must say the same day |
| `clients`, `securities`, `trades`, `orders`, our own | UTF-8 | A point, no commas | An empty cell | Days year first. `placed_at` in UTC |

## What happens to a line that is refused

It goes into `work/refused.csv` with its list, its line and the reason. It is not in the database. Somebody writes to the sender. When a better list comes, it is read again.

## Which day a file is about

- The price lists say it in their title.
- The two lists of the Central Bank do not say it. They get the day on which we fetched them.
- Our own four files are as they stood on the evening of 2 February 2026.

## What is not ours to decide

- **May and June 2025 have the same eight inflation figures.** `checks/months_alike.sql` finds them. We have kept both as they are on the list. Only the National Bureau of Statistics can say whether that is right.
- **January 2025 was 24.48 when the Central Bank spoke of it on 20 February 2025, and is 27.61 on the list of 26 December 2026.** Both are right for their day.
